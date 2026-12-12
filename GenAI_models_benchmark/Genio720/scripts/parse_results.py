#!/usr/bin/env python3
"""Offline parser for stdout/stderr raw logs -> parsed.json."""
from __future__ import annotations

import argparse
import json
import re
import statistics
from pathlib import Path

from board_common import ROOT, load_models

RAW = ROOT / "data" / "raw" / "pr2"
OUT = ROOT / "reports" / "generated" / "parsed.json"

PATTERNS = {
    "decode_tps": re.compile(r"(?:Generative Mode:\s*)([0-9.]+)\s*(?:tok/s|token/s)"),
    "prompt_tps": re.compile(r"(?:Prompt Mode:\s*)([0-9.]+)\s*(?:tok/s|token/s)"),
    "prompt_incl_vision_tps": re.compile(r"Prompt Mode \(incl\. vision\):\s*([0-9.]+)\s*tok/s"),
    # 视觉编码：Qwen3-VL 为 "Done CLIP dla inference in: Xs"，Gemma4 为 "Done Gemma4 vision encoder inference in: Xs"
    "vit_s": re.compile(r"Done (?:CLIP dla|Gemma4 vision encoder) inference in:\s*([0-9.]+)s"),
    "init_s": re.compile(r"Done (?:model|LLaVA) init\.?\s*\(Time taken:\s*([0-9.]+)s\)"),
    "analyze_s": re.compile(r"Done analyzing prompt(?: \(Total \d+ tokens\))? in ([0-9.]+)s"),
    "swap_s": re.compile(r"(?:Done model hot swapping|Hot swap done)\.?\s*\(?(?:Time taken:\s*)?([0-9.]+)s"),
    "audio_encoder_s": re.compile(r"Audio encoder done in\s*([0-9.]+)s"),
    "audio_encoder_ms": re.compile(r"Encoder \(after WAV loaded -> encoder done\):\s*([0-9.]+) ms"),
    "ttft_runner_ms": re.compile(r"TTFT:\s*([0-9.]+)\s*ms"),
    "prompt_tokens": re.compile(r"(?:Prompt tokens:|Num prompt tokens:|Total)\s*(\d+)"),
    "response_max": re.compile(r"Response \[[^\]]*Max (?:Length|=)\s*=\s*(\d+)"),
}


def parse_text(text: str) -> dict:
    out: dict[str, object] = {}
    for key, pat in PATTERNS.items():
        vals = [float(x) for x in pat.findall(text)]
        if vals:
            out[key] = vals[-1] if key in {"decode_tps", "prompt_tps", "prompt_incl_vision_tps", "vit_s"} else vals[0]
    if "vit_s" in out:
        out["vit_ms"] = round(float(out["vit_s"]) * 1000.0, 2)
    out["transcript"] = extract_transcript(text)
    return out


def extract_transcript(text: str) -> str:
    m = re.search(r"Transcription:\s*(.+)", text)
    if m:
        return m.group(1).strip()
    m = re.search(r"Response \[[^\]]+\]:\s*\n(.+?)(?=\n\[Latency\]|\Z)", text, re.S)
    if m:
        return m.group(1).strip()
    return ""


def aggregate(values: list[float]) -> dict:
    return {
        "mean": round(statistics.mean(values), 4),
        "min": round(min(values), 4),
        "max": round(max(values), 4),
        "n": len(values),
    }


def delta_pct(mean: float, published: float) -> float | None:
    if not published:
        return None
    return round((mean - published) / published * 100, 2)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw", default=str(RAW))
    ap.add_argument("--out", default=str(OUT))
    args = ap.parse_args()
    cfg = load_models()
    model_map = {m["id"]: m for m in cfg["models"]}
    raw_root = Path(args.raw)

    result: dict[str, dict] = {}
    for run_dir in sorted(raw_root.glob("*/run[123]/")):
        mid = run_dir.parent.name
        model = model_map.get(mid)
        if not model:
            continue
        stdout_path = run_dir / "stdout.txt"
        if not stdout_path.exists():
            print(f"skip incomplete run: {run_dir}")
            continue
        stdout = stdout_path.read_text(encoding="utf-8", errors="replace")
        parsed = parse_text(stdout)
        result.setdefault(mid, {"category": model["category"], "runs": {}, "answers": []})
        result[mid]["runs"][run_dir.name] = parsed
        if parsed.get("transcript"):
            result[mid]["answers"].append(parsed["transcript"])
        meta_path = run_dir / "meta.json"
        if meta_path.exists():
            meta = json.loads(meta_path.read_text(encoding="utf-8"))
            result[mid].setdefault("wall_sec", []).append(meta.get("wall_sec", 0))

    for mid, entry in result.items():
        model = model_map[mid]
        pub = model.get("mtk_published") or {}
        metrics = {}
        for key in ("decode_tps", "prompt_tps", "prompt_incl_vision_tps", "vit_ms", "audio_encoder_ms",
                    "ttft_runner_ms", "init_s", "analyze_s", "swap_s", "prompt_tokens", "response_max"):
            vals = [r[key] for r in entry["runs"].values() if key in r]
            if vals:
                agg = aggregate([float(v) for v in vals])
                if key in pub:
                    agg["delta_pct"] = delta_pct(agg["mean"], float(pub[key]))
                metrics[key] = agg
        # VLM 口径统一：MTK 发布值的 prompt_tps 可能对应 incl-vision 或 prefill-only。
        basis = model.get("prompt_basis")
        if basis == "incl_vision" and "prompt_incl_vision_tps" in metrics and "prompt_tps" in pub:
            metrics["prompt_incl_vision_tps"]["delta_pct"] = delta_pct(
                metrics["prompt_incl_vision_tps"]["mean"], float(pub["prompt_tps"]))
            metrics["prompt_tps"].pop("delta_pct", None)   # 该口径无可比基准
        elif basis == "prefill_only" and "prompt_tps" in metrics and "prompt_tps" in pub:
            metrics["prompt_tps"]["delta_pct"] = delta_pct(
                metrics["prompt_tps"]["mean"], float(pub["prompt_tps"]))
            metrics["prompt_incl_vision_tps"].pop("delta_pct", None) if "prompt_incl_vision_tps" in metrics else None
        if "wall_sec" in entry:
            metrics["wall_sec"] = aggregate(entry["wall_sec"])
        entry["metrics"] = metrics
        answers = entry.get("answers", [])
        entry["answer_consistent"] = len(set(answers)) <= 1 if answers else None
        entry["known_issues"] = model.get("known_issues", [])
        entry["not_like_for_like"] = any(
            d.get("not_like_for_like") for d in (model.get("deviations") or [])
        )

    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"parsed {len(result)} models -> {out_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

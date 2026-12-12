#!/usr/bin/env python3
"""Build summary.md, per_model/*.md, compare.csv from parsed.json."""
from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path

import pandas as pd
from jinja2 import Environment, FileSystemLoader, select_autoescape

from board_common import ROOT, load_models, runnable_models

GENERATED = ROOT / "reports" / "generated"
TEMPLATES = ROOT / "templates"
PARSED = GENERATED / "parsed.json"


def fmt(value, digits: int = 2) -> str:
    if value is None:
        return ""
    if isinstance(value, float):
        return f"{value:.{digits}f}"
    return str(value)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", default=str(PARSED))
    ap.add_argument("--out", default=str(GENERATED))
    args = ap.parse_args()
    parsed = json.loads(Path(args.input).read_text(encoding="utf-8"))
    cfg = load_models()
    model_map = {m["id"]: m for m in cfg["models"]}
    threshold = 5.0
    env = Environment(loader=FileSystemLoader(str(TEMPLATES)), autoescape=select_autoescape())

    rows = []
    over_rows = []
    models_for_unverified = []
    csv_rows = []
    for mid, entry in parsed.items():
        model = model_map[mid]
        metrics = entry.get("metrics", {})
        dec = metrics.get("decode_tps", {})
        prompt = metrics.get("prompt_tps", {})
        incl = metrics.get("prompt_incl_vision_tps", {})
        vit = metrics.get("vit_ms", {})
        # VLM 按 MTK 口径选择对应的 prompt 指标
        if model.get("prompt_basis") == "incl_vision" and incl:
            prompt_shown = dict(incl)
            prompt_label = "incl.vision"
        else:
            prompt_shown = prompt
            prompt_label = "prefill"
        pub = model.get("mtk_published") or {}
        rows.append({
            "id": mid,
            "category": model["category"],
            "decode": fmt(dec.get("mean")),
            "decode_delta": fmt(dec.get("delta_pct")),
            "prompt": fmt(prompt_shown.get("mean")),
            "prompt_delta": fmt(prompt_shown.get("delta_pct")),
            "prompt_label": prompt_label,
            "vit": fmt(vit.get("mean")),
            "consistent": "YES" if entry.get("answer_consistent") else "NO/UNKNOWN",
        })
        prompt_pub_key = "prompt_tps"
        for name, agg in (("decode_tps", dec), ("prompt_tps", prompt_shown), ("vit_ms", vit)):
            d = agg.get("delta_pct")
            if d is not None and abs(d) > threshold:
                over_rows.append({
                    "id": mid,
                    "metric": name,
                    "value": agg.get("mean"),
                    "published": pub.get(name, ""),
                    "delta_pct": d,
                    "reason": "[UNVERIFIED]" if "UNVERIFIED" in " ".join(model.get("known_issues", [])) else "cause pending",
                })
        models_for_unverified.append({
            "id": mid,
            "known_issues": model.get("known_issues", []),
            "not_like_for_like": entry.get("not_like_for_like", False),
        })
        csv_rows.append({
            "model": mid,
            "category": model["category"],
            "decode_mean": dec.get("mean"),
            "decode_min": dec.get("min"),
            "decode_max": dec.get("max"),
            "decode_delta_pct": dec.get("delta_pct"),
            "prompt_mean": prompt_shown.get("mean"),
            "prompt_delta_pct": prompt_shown.get("delta_pct"),
            "prompt_basis": prompt_label,
            "vit_mean": vit.get("mean"),
            "answer_consistent": entry.get("answer_consistent"),
        })

    summary = env.get_template("report.md.j2").render(
        runnable_count=len(runnable_models(cfg)),
        parsed_count=len(parsed),
        threshold=threshold,
        over_threshold_count=len(over_rows),
        inconsistent_count=sum(1 for r in rows if r["consistent"].startswith("NO")),
        rows=rows,
        over_rows=over_rows,
        models=models_for_unverified,
    )
    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "summary.md").write_text(summary, encoding="utf-8")

    per_dir = out_dir / "per_model"
    per_dir.mkdir(parents=True, exist_ok=True)
    for mid, entry in parsed.items():
        model = model_map[mid]
        pub = model.get("mtk_published") or {}
        metric_rows = []
        basis = model.get("prompt_basis")
        prompt_key = "prompt_incl_vision_tps" if (basis == "incl_vision" and entry.get("metrics", {}).get("prompt_incl_vision_tps")) else "prompt_tps"
        for key, name in (("decode_tps", "A1 Decode"), (prompt_key, "A3 Prompt Mode"), ("prompt_tps", "A3 Prompt Mode (prefill only)"),
                          ("prompt_incl_vision_tps", "A3 Prompt Mode (incl. vision)"), ("vit_ms", "A4 ViT"), ("audio_encoder_ms", "B1 Audio encoder")):
            agg = entry.get("metrics", {}).get(key)
            if not agg or (key == prompt_key and name == "A3 Prompt Mode (prefill only)"):
                continue
            metric_rows.append({
                "name": name,
                "mean": agg.get("mean"),
                "min": agg.get("min"),
                "max": agg.get("max"),
                "published": pub.get("prompt_tps" if key.startswith("prompt") else key, ""),
                "delta": agg.get("delta_pct", ""),
            })
        text = env.get_template("per_model.md.j2").render(
            model=model,
            deviations="; ".join(d["description"] for d in model.get("deviations", []) or []),
            metrics=metric_rows,
            consistency="一致" if entry.get("answer_consistent") else "异常或未取得",
        )
        (per_dir / f"{mid}.md").write_text(text, encoding="utf-8")

    pd.DataFrame(csv_rows).to_csv(out_dir / "compare.csv", index=False)
    print(f"report written: {out_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

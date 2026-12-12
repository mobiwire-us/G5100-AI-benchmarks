#!/usr/bin/env python3
"""Extract PR2 figures from genio720-part1-benchmarks.md tables."""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOC = ROOT / "genio720-part1-benchmarks.md"
OUT = ROOT / "reports" / "generated" / "part1_pr2.json"

# 章节标题 -> 模型 id
SECTIONS = {
    "1.1 Qwen3-0.6B": "qwen3-0.6b",
    "1.2 Qwen3-1.7B": "qwen3-1.7b",
    "1.3 Qwen3-4B": "qwen3-4b",
    "1.4 Qwen3-8B": "qwen3-8b",
    "1.5 gemma3-1B": "gemma3-1b",
    "1.6 gemma3-4B": "gemma3-4b",
    "1.7 llama3.2-1B": "llama3.2-1b",
    "1.8 llama3.2-3B": "llama3.2-3b",
    "1.9 Qwen3-VL-2B": "qwen3vl-2b",
    "1.11 Gemma4-E2B": "gemma4-e2b",
    "1.12 Qwen3.5-2B": "qwen3.5-2b",
    "1.13 Qwen3.5-4B": "qwen3.5-4b",
    "1.14 Whisper-base": "whisper-base-8w16a",
    "1.15 Qwen3-ASR-0.6B": "qwen3-asr-0.6b",
    "1.16 Moonshine-Tiny": "moonshine-tiny",
}


def num(s: str) -> float | None:
    """Extract first numeric value from a cell like '21.60' or '503.4 (502.5-504.2)'."""
    m = re.search(r"-?\d+(?:\.\d+)?", s.replace(",", ""))
    return float(m.group()) if m else None


def main() -> int:
    lines = DOC.read_text(encoding="utf-8").splitlines()
    current: str | None = None
    result: dict[str, dict[str, float]] = {}
    pr2_idx: int | None = None

    for i, line in enumerate(lines):
        # 识别章节
        for prefix, mid in SECTIONS.items():
            if line.startswith("#### " + prefix):
                current = mid
                result.setdefault(current, {})
                pr2_idx = None
                break

        if not current or not line.startswith("|"):
            continue
        cells = [c.strip() for c in line.strip("|").split("|")]
        if len(cells) < 5:
            continue
        metric = cells[0]
        # 排除 Cross-vendor Comparison 表（其表头无 PR2 列，靠 pr2_idx 继承会误入）
        if line.startswith("| platform |"):
            pr2_idx = None
            continue

        # 表头行：确定 PR2 列位置（不同章节列数可能不同）
        if metric == "metric":
            try:
                pr2_idx = next(k for k, h in enumerate(cells) if "PR2" in h)
            except StopIteration:
                pr2_idx = None
            continue
        if metric.startswith("---") or pr2_idx is None:
            continue
        if pr2_idx >= len(cells):
            continue
        val = num(cells[pr2_idx])
        if val is not None:
            result[current][metric] = val

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"extracted {len(result)} models -> {OUT}")
    for k, v in result.items():
        print(f"  {k}: {len(v)} metrics")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

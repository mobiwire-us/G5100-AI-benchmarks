#!/usr/bin/env python3
"""Verify local model packages without touching the board."""
from __future__ import annotations

import argparse
import json
import zipfile
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
CONFIG = ROOT / "config" / "models.yaml"
MODELS_DIR = ROOT / "models"
OUT = ROOT / "reports" / "generated" / "missing_assets.md"


def load_models() -> dict:
    return yaml.safe_load(CONFIG.read_text(encoding="utf-8"))


def check_zip(path: Path, model: dict) -> list[str]:
    issues: list[str] = []
    if not path.exists():
        return [f"package missing: {path.name}"]
    if not zipfile.is_zipfile(path):
        return [f"not a valid zip: {path.name}"]
    with zipfile.ZipFile(path) as zf:
        names = set(zf.namelist())
        prefix = (model.get("package_prefix") or model["id"]) + "/"
        required = []
        if model.get("config_yaml"):
            required.append(prefix + "scripts/" + model["config_yaml"])
        for p in model.get("prompts", []) or []:
            required.append(prefix + "scripts/" + p)
        for p in model.get("images", []) or []:
            required.append(prefix + "scripts/" + p)
        if model.get("wav"):
            required.append(prefix + "scripts/" + model["wav"])
        missing = [r for r in required if r not in names]
        if missing:
            issues.append("missing in zip: " + ", ".join(missing))
    return issues


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", action="store_true", help="print JSON summary")
    args = ap.parse_args()
    cfg = load_models()
    rows = []
    for m in cfg["models"]:
        status = m["status"]
        path = MODELS_DIR / m["package"]
        if status == "broken":
            rows.append((m["id"], "BROKEN", m.get("broken_reason", "")))
            continue
        if status == "pending_redownload":
            if path.exists() and zipfile.is_zipfile(path):
                rows.append((m["id"], "REDOWNLOADED", "valid zip present; refresh config_yaml/prompts from package and set status: runnable"))
            else:
                rows.append((m["id"], "PENDING", m.get("pending_reason", "")))
            continue
        issues = check_zip(path, m)
        rows.append((m["id"], "OK" if not issues else "FAIL", "; ".join(issues)))
    for s in cfg.get("skip_records", []):
        rows.append((s["id"], "SKIP", s["reason"]))

    lines = ["# Missing / unusable assets", "", "| model | status | reason |", "|---|---|---|"]
    for mid, st, reason in rows:
        lines.append(f"| {mid} | {st} | {reason} |")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")

    if args.json:
        print(json.dumps([{"id": r[0], "status": r[1], "reason": r[2]} for r in rows], ensure_ascii=False, indent=2))
    else:
        for mid, st, reason in rows:
            print(f"{mid:24s} {st:6s} {reason}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

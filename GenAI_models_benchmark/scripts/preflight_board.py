#!/usr/bin/env python3
"""Fail-fast board preflight: SSH, kernel, disk, runners, ASR model registry."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from board_common import ROOT, connect, exec_cmd, load_board_env, load_models, mask_env, runnable_models

REPORT = ROOT / "reports" / "generated" / "preflight.json"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--skip-ssh", action="store_true", help="only dump config; no board access")
    args = ap.parse_args()
    env = load_board_env()
    cfg = load_models()
    models = runnable_models(cfg)
    results: dict[str, object] = {"env": mask_env(env), "profile": cfg.get("profile"), "checks": {}}

    if args.skip_ssh:
        REPORT.parent.mkdir(parents=True, exist_ok=True)
        REPORT.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
        print("config only (--skip-ssh); no board checks")
        return 0

    try:
        client = connect(env)
    except Exception as exc:
        print(f"PREFLIGHT FAIL: SSH unreachable: {exc}")
        results["checks"]["ssh"] = {"ok": False, "error": str(exc)}
        REPORT.parent.mkdir(parents=True, exist_ok=True)
        REPORT.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
        return 2

    checks = results["checks"]
    with client:
        rc, out, err = exec_cmd(client, "uname -r")
        kernel = out.strip()
        expected = env.get("EXPECTED_KERNEL", "6.6.152")
        checks["kernel"] = {
            "ok": rc == 0 and kernel.startswith(expected),
            "actual": kernel,
            "expected_prefix": expected,
        }

        rc, release, _ = exec_cmd(client, "cat /etc/rity-release 2>/dev/null || cat /etc/os-release 2>/dev/null | head -8")
        checks["release"] = {"ok": rc == 0, "content": release.strip()[:500]}

        rc, df, _ = exec_cmd(client, "df -k /usr/share/llm /data 2>/dev/null || df -k /")
        checks["disk"] = {"ok": rc == 0, "output": df.strip()}

        needed = sorted({m["runner"] for m in models if m.get("runner_source") == "image"})
        rc, which, _ = exec_cmd(client, "for t in " + " ".join(needed) + "; do command -v $t || echo MISSING:$t; done")
        missing = [line.split(":", 1)[1] for line in which.splitlines() if line.startswith("MISSING:")]
        checks["runners"] = {"ok": not missing, "needed": needed, "missing": missing, "output": which.strip()}

        rc, asr_list, _ = exec_cmd(client, "asr_cmdline_tool --list 2>&1 || true")
        checks["asr_models"] = {"ok": rc == 0, "output": asr_list.strip()[:1000]}

    ok = all(isinstance(v, dict) and v.get("ok", False) for v in checks.values())
    results["ok"] = ok
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
    for k, v in checks.items():
        print(f"[{k}] {'OK' if v.get('ok') else 'FAIL'}")
    print(f"preflight report: {REPORT}")
    return 0 if ok else 3


if __name__ == "__main__":
    sys.exit(main())

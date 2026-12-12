#!/usr/bin/env python3
"""Serial benchmark runner: 1 warmup + 3 measured runs per model."""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

from board_common import (
    ROOT, apply_performance_mode, connect, exec_cmd,
    load_board_env, load_models, runnable_models,
)
from command_builder import shell_line

RAW = ROOT / "data" / "raw" / "pr2"
STATE = ROOT / "data" / "raw" / "pr2" / "_state.json"


def texts_hash(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8", "replace")).hexdigest()


def collect_answers(stdout: str) -> list[str]:
    """Extract response blocks between 'Response' markers."""
    out, cur, collecting = [], [], False
    for line in stdout.splitlines():
        if line.startswith("Response [") or "Transcription:" in line:
            if collecting and cur:
                out.append("\n".join(cur).strip())
            cur, collecting = [], True
            if "Transcription:" in line:
                cur.append(line.split("Transcription:", 1)[1].strip())
            continue
        if collecting and ("[Latency]" in line or line.startswith("====")):
            if cur:
                out.append("\n".join(cur).strip())
            cur, collecting = [], False
            continue
        if collecting:
            cur.append(line)
    if collecting and cur:
        out.append("\n".join(cur).strip())
    return out


def run_one(client, model: dict, run_id: str, variant: str, dry_run: bool) -> dict:
    cmd = shell_line(model, variant)
    out_dir = RAW / model["id"] / run_id
    meta = {"model": model["id"], "run": run_id, "variant": variant, "command": cmd}
    if dry_run:
        return meta
    out_dir.mkdir(parents=True, exist_ok=False) if not out_dir.exists() else None
    env = load_board_env()
    hz = float(env.get("MONITOR_HZ_ASR" if model["category"] == "asr" else "MONITOR_HZ_LLM", 0.88))
    try:
        from monitor_board import start_monitor, stop_monitor
        mon = start_monitor(client, out_dir, hz)
    except Exception as exc:
        mon = None
        print(f"WARN monitor start failed for {model['id']}/{run_id}: {exc}")
    t0 = datetime.now(timezone.utc)
    rc, stdout, stderr = exec_cmd(client, cmd, timeout=int(env.get("TIMEOUT_SEC", 420)))
    t1 = datetime.now(timezone.utc)
    if mon:
        try:
            meta["monitor"] = stop_monitor(client, out_dir, mon)
        except Exception as exc:
            meta["monitor_error"] = str(exc)
    (out_dir / "stdout.txt").write_text(stdout, encoding="utf-8")
    (out_dir / "stderr.txt").write_text(stderr, encoding="utf-8")
    answers = collect_answers(stdout)
    meta.update({
        "exit_code": rc,
        "start_utc": t0.isoformat(),
        "end_utc": t1.isoformat(),
        "wall_sec": (t1 - t0).total_seconds(),
        "answers": answers,
        "answers_sha256": texts_hash("\n---\n".join(answers)),
    })
    (out_dir / "meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    return meta


def load_state() -> dict:
    if STATE.exists():
        return json.loads(STATE.read_text(encoding="utf-8"))
    return {}


def save_state(state: dict) -> None:
    STATE.parent.mkdir(parents=True, exist_ok=True)
    STATE.write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding="utf-8")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--resume", action="store_true")
    ap.add_argument("--model", help="limit to one model id")
    args = ap.parse_args()
    cfg = load_models()
    models = runnable_models(cfg)
    if args.model:
        models = [m for m in models if m["id"] == args.model]

    if args.dry_run:
        for m in models:
            for run in ["run0_warmup", "run1", "run2", "run3"]:
                r = run_one(None, m, run, "record", True)
                print(f"{m['id']:24s} {run:12s} {r['command']}")
            for dev in m.get("deviations", []) or []:
                r = run_one(None, m, f"dev_{dev['id']}", dev["id"], True)
                print(f"{m['id'] + '/' + dev['id']:24s} dev          {r['command']}")
        return 0

    env = load_board_env()
    try:
        client = connect(env)
    except Exception as exc:
        print(f"benchmark FAIL: SSH unreachable: {exc}")
        return 2

    state = load_state() if args.resume else {}
    cooldown = float(env.get("COOLDOWN_SEC", 5))
    with client:
        for m in models:
            perf = apply_performance_mode(client)
            print(f"[{m['id']}] performance mode: {'OK' if perf.get('ok') else 'FAIL'} {perf.get('governors', {})}", flush=True)
            if not perf.get("ok"):
                print(f"WARN performance mode failed for {m['id']}: {perf.get('error') or perf.get('stderr')}")
            for run in ["run0_warmup", "run1", "run2", "run3"]:
                key = f"{m['id']}/{run}"
                if args.resume and key in state:
                    print(f"skip {key} (resume)")
                    continue
                print(f"run {key} ...", flush=True)
                meta = run_one(client, m, run, "record", False)
                state[key] = meta
                save_state(state)
                if meta["exit_code"] != 0:
                    print(f"WARN {key} exit={meta['exit_code']}")
                time.sleep(cooldown)
            for dev in m.get("deviations", []) or []:
                key = f"{m['id']}/dev_{dev['id']}"
                if args.resume and key in state:
                    continue
                print(f"run {key} ...", flush=True)
                meta = run_one(client, m, f"dev_{dev['id']}", dev["id"], False)
                state[key] = meta
                save_state(state)
                time.sleep(cooldown)
    return 0


if __name__ == "__main__":
    sys.exit(main())

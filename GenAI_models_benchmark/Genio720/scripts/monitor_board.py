#!/usr/bin/env python3
"""Board-side resource sampling helpers (start/stop + pull JSONL)."""
from __future__ import annotations

import json
import tempfile
from pathlib import Path

from jinja2 import Environment, FileSystemLoader

from board_common import ROOT, exec_cmd

TEMPLATES = ROOT / "templates"
REMOTE_SCRIPT = "/tmp/g720_monitor.sh"
TEMP_PATHS = [
    "/sys/class/thermal/thermal_zone0/temp",
    "/sys/class/thermal/thermal_zone1/temp",
]


def render_monitor(out_file: str, stop_file: str, hz: float, temp_path: str = TEMP_PATHS[0]) -> str:
    env = Environment(loader=FileSystemLoader(str(TEMPLATES)))
    return env.get_template("monitor.sh.j2").render(
        out_file=out_file, stop_file=stop_file, hz=hz, temp_path=temp_path
    )


def start_monitor(client, run_dir: Path, hz: float) -> dict:
    """Upload and background-start sampler; return handles for stop_monitor."""
    out_remote = f"/tmp/g720_monitor_{run_dir.parent.name}_{run_dir.name}.jsonl"
    stop_remote = out_remote + ".stop"
    script = render_monitor(out_remote, stop_remote, hz)
    sftp = client.open_sftp()
    with sftp.file(REMOTE_SCRIPT, "w") as fh:
        fh.write(script)
    sftp.close()
    exec_cmd(client, f"chmod +x {REMOTE_SCRIPT}; rm -f {stop_remote} {out_remote}; "
                     f"nohup sh {REMOTE_SCRIPT} >/dev/null 2>&1 &")
    return {"out_remote": out_remote, "stop_remote": stop_remote, "hz": hz}


def stop_monitor(client, run_dir: Path, handle: dict) -> dict:
    """Signal stop, wait briefly, pull JSONL into run_dir; return summary."""
    exec_cmd(client, f"touch {handle['stop_remote']}; sleep 1")
    run_dir.mkdir(parents=True, exist_ok=True)
    local = run_dir / "monitor.jsonl"
    sftp = client.open_sftp()
    try:
        sftp.get(handle["out_remote"], str(local))
    finally:
        sftp.close()
    exec_cmd(client, f"rm -f {handle['out_remote']} {handle['stop_remote']}")
    samples = []
    if local.exists():
        for line in local.read_text(encoding="utf-8", errors="replace").splitlines():
            try:
                samples.append(json.loads(line))
            except json.JSONDecodeError:
                continue
    return {"samples": len(samples), "file": str(local)}


def summarize_monitor(run_dir: Path) -> dict:
    """Offline summary of A9/A12/A16 from monitor.jsonl."""
    p = run_dir / "monitor.jsonl"
    if not p.exists():
        return {}
    vals: dict[str, list[float]] = {}
    for line in p.read_text(encoding="utf-8", errors="replace").splitlines():
        try:
            row = json.loads(line)
        except json.JSONDecodeError:
            continue
        for k in ("cpu_pct", "memavailable_kb", "soc_temp_mc"):
            if k in row:
                vals.setdefault(k, []).append(float(row[k]))
    out = {}
    for k, xs in vals.items():
        out[k] = {"mean": round(sum(xs) / len(xs), 3), "max": max(xs), "min": min(xs), "n": len(xs)}
    return out

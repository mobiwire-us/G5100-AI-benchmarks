#!/usr/bin/env python3
"""Monitor batch progress and push updates to WeCom webhook."""
from __future__ import annotations

import argparse
import json
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WEBHOOK = "https://qyapi.weixin.qq.com/cgi-bin/webhook/send?key=b6f1ac83-053f-4cbf-a01b-6159fd085e94"
RAW = ROOT / "data" / "raw" / "pr2"
STATE = RAW / "_state.json"
LOG = ROOT / "batch_run.log"
ALL_MODELS = [
    "qwen3-0.6b", "qwen3-1.7b", "gemma3-1b", "gemma3-4b",
    "llama3.2-1b", "llama3.2-3b", "qwen3vl-2b", "gemma4-e2b",
    "qwen3.5-2b", "qwen3.5-4b", "whisper-base-8w16a",
    "qwen3-asr-0.6b", "moonshine-tiny",
]


def push(text: str) -> bool:
    payload = json.dumps({"msgtype": "text", "text": {"content": text}}, ensure_ascii=False).encode()
    req = urllib.request.Request(WEBHOOK, data=payload, headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=10) as r:
            result = json.loads(r.read().decode())
        return result.get("errcode") == 0
    except Exception as exc:
        print(f"push failed: {exc}")
        return False


def completed_models() -> list[str]:
    """A model is complete when it has run1/run2/run3 meta.json."""
    out = []
    for m in ALL_MODELS:
        d = RAW / m
        if all((d / f"run{i}" / "meta.json").exists() for i in (1, 2, 3)):
            out.append(m)
    return out


def current_model() -> str:
    log = LOG.read_text(encoding="utf-8", errors="replace") if LOG.exists() else ""
    lines = [l for l in log.splitlines() if l.startswith("=== [") and "] run " in l]
    return lines[-1].split("]")[0].replace("=== [", "") if lines else "unknown"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--test", action="store_true", help="send a test message")
    ap.add_argument("--report", action="store_true", help="send one progress snapshot")
    args = ap.parse_args()

    if args.test:
        ok = push("G720 Benchmark 进度推送测试：连通正常")
        print("test push:", "OK" if ok else "FAIL")
        return 0 if ok else 1

    done = completed_models()
    total = len(ALL_MODELS)
    text = (
        f"G720 EVK Benchmark 进度 ({len(done)}/{total})\n"
        f"完成: {', '.join(done) if done else '无'}\n"
        f"当前: {current_model()}\n"
        f"剩余: {', '.join(m for m in ALL_MODELS if m not in done)}\n"
        f"性能模式: ON | 1预热+3正式轮"
    )
    ok = push(text)
    print(text)
    print("push:", "OK" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())

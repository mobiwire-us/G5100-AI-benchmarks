#!/bin/bash
cd "$(dirname "$0")"
VENV=.venv/bin/python
echo "=== QWEN3-4B START $(date -u +%H:%M:%S) UTC ==="
echo "=== deploy $(date -u +%H:%M:%S) ==="
$VENV scripts/deploy_board.py --model qwen3-4b --parallel 4 || { echo "DEPLOY FAIL"; exit 1; }
echo "=== run $(date -u +%H:%M:%S) ==="
$VENV scripts/run_benchmark.py --model qwen3-4b || echo "RUN FAIL"
echo "=== cleanup $(date -u +%H:%M:%S) ==="
timeout 12 ssh -o StrictHostKeyChecking=no root@192.168.3.160 "rm -rf /usr/share/llm/qwen3-4b" 2>/dev/null || true
echo "=== QWEN3-4B DONE $(date -u +%H:%M:%S) UTC ==="

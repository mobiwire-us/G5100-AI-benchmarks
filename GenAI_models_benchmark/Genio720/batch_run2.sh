#!/bin/bash
cd "$(dirname "$0")"
VENV=.venv/bin/python
echo "=== BATCH2 START $(date -u +%H:%M:%S) UTC ==="
for m in qwen3-4b qwen3-8b; do
    echo "=== [$m] deploy $(date -u +%H:%M:%S) ==="
    $VENV scripts/deploy_board.py --model "$m" --parallel 4 || { echo "DEPLOY FAIL $m"; continue; }
    echo "=== [$m] run $(date -u +%H:%M:%S) ==="
    $VENV scripts/run_benchmark.py --model "$m" || echo "RUN FAIL $m"
    echo "=== [$m] cleanup $(date -u +%H:%M:%S) ==="
    timeout 12 ssh -o StrictHostKeyChecking=no root@192.168.3.160 "rm -rf /usr/share/llm/$m" 2>/dev/null || true
done
echo "=== BATCH2 DONE $(date -u +%H:%M:%S) UTC ==="

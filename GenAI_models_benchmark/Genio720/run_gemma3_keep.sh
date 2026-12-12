#!/bin/bash
# gemma3 修正版重跑；上传后保留在板卡（不 cleanup），节省重复上传时间。
cd "$(dirname "$0")"
VENV=.venv/bin/python
for m in gemma3-1b gemma3-4b; do
  echo "=== [$m] deploy $(date -u +%H:%M:%S) ==="
  $VENV scripts/deploy_board.py --model "$m" --parallel 4 || { echo "DEPLOY FAIL $m"; continue; }
  echo "=== [$m] run $(date -u +%H:%M:%S) ==="
  $VENV scripts/run_benchmark.py --model "$m" 2>&1 | tail -25
  echo "=== [$m] kept on board (no cleanup) $(date -u +%H:%M:%S) ==="
done
echo "=== GEMMA3 KEEP DONE $(date -u +%H:%M:%S) ==="

#!/bin/bash
cd "$(dirname "$0")"
VENV=.venv/bin/python
for m in gemma3-1b gemma3-4b; do
  echo "=== [$m] deploy $(date -u +%H:%M:%S) ==="
  $VENV scripts/deploy_board.py --model "$m" --parallel 4 || { echo "DEPLOY FAIL $m"; continue; }
  echo "=== [$m] run $(date -u +%H:%M:%S) ==="
  $VENV scripts/run_benchmark.py --model "$m" 2>&1 | tail -20
  echo "=== [$m] cleanup $(date -u +%H:%M:%S) ==="
  timeout 12 ssh -o StrictHostKeyChecking=no root@192.168.3.160 "rm -rf /usr/share/llm/$m" 2>/dev/null || true
done
echo "=== GEMMA3 DONE $(date -u +%H:%M:%S) ==="

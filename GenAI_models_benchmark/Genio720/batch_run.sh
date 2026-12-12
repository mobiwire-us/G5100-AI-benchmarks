#!/bin/bash
cd "$(dirname "$0")"
VENV=.venv/bin/python
MODELS="qwen3-1.7b gemma3-1b gemma3-4b llama3.2-1b llama3.2-3b qwen3vl-2b gemma4-e2b qwen3.5-2b qwen3.5-4b whisper-base-8w16a qwen3-asr-0.6b moonshine-tiny"
echo "=== BATCH START $(date -u +%H:%M:%S) UTC ==="
for m in $MODELS; do
    echo "=== [$m] deploy $(date -u +%H:%M:%S) ==="
    $VENV scripts/deploy_board.py --model "$m" --parallel 4 || { echo "DEPLOY FAIL $m"; continue; }
    echo "=== [$m] run $(date -u +%H:%M:%S) ==="
    $VENV scripts/run_benchmark.py --model "$m" || echo "RUN FAIL $m"
    echo "=== [$m] cleanup $(date -u +%H:%M:%S) ==="
    timeout 12 ssh -o StrictHostKeyChecking=no root@192.168.3.160 "rm -rf /usr/share/llm/$m" 2>/dev/null || true
done
echo "=== BATCH DONE $(date -u +%H:%M:%S) UTC ==="

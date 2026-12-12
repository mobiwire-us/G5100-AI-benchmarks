#!/bin/bash
# Watch batch progress and push WeCom updates on each model completion.
cd "$(dirname "$0")/.."
VENV=.venv/bin/python
LAST=""
while true; do
    DONE=$($VENV - <<'PY'
import sys
sys.path.insert(0,'scripts')
from notify_progress import completed_models
print(','.join(completed_models()))
PY
)
    if [ "$DONE" != "$LAST" ]; then
        $VENV scripts/notify_progress.py --report
        LAST="$DONE"
    fi
    # exit when batch process is gone
    if ! pgrep -f 'bash batch_run.sh' > /dev/null; then
        $VENV scripts/notify_progress.py --report
        curl -s -X POST "https://qyapi.weixin.qq.com/cgi-bin/webhook/send?key=b6f1ac83-053f-4cbf-a01b-6159fd085e94" \
            -H "Content-Type: application/json" \
            -d '{"msgtype":"text","text":{"content":"G720 EVK Benchmark 批量执行进程已结束，请查看最终报告。"}}' > /dev/null
        break
    fi
    sleep 30
done

#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
if [ ! -d .venv ]; then
  python3 -m venv --system-site-packages .venv
fi
# 优先复用系统已有依赖；仅在 PyPI 可达时补齐缺失项。
.venv/bin/python -m pip install -r requirements.txt --disable-pip-version-check \
  >/dev/null 2>&1 || echo "WARNING: pip install failed; using system site packages"
.venv/bin/python - <<'PY'
mods = ['paramiko', 'yaml', 'jinja2', 'pandas']
for m in mods:
    __import__(m)
print('bootstrap ok:', __import__('sys').version.split()[0])
PY

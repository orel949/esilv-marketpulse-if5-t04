#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."

if command -v python >/dev/null; then PY=python; else PY=python3; fi
"$PY" -m venv .venv

if [ -f .venv/Scripts/activate ]; then
    source .venv/Scripts/activate
else
    source .venv/bin/activate
fi

python -m pip install -r requirements.txt -r requirements-dev.txt
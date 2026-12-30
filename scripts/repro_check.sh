#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."

# Check that a fresh clone of main installs, passes its tests and builds the app.
repo_url="$(git remote get-url origin)"
target="/tmp/marketpulse-repro"

rm -rf "$target"
git clone "$repo_url" "$target"
cd "$target"

if command -v python >/dev/null; then PY=python; else PY=python3; fi
"$PY" -m venv .venv
if [ -f .venv/Scripts/activate ]; then
    source .venv/Scripts/activate
else
    source .venv/bin/activate
fi

python -m pip install -r requirements.txt -r requirements-dev.txt

echo "Date: $(date +%Y-%m-%d)"
echo "Commit: $(git rev-parse --short HEAD)"
python --version
python -m pytest -q
PYTHONPATH=src python -c "from app.dashboard import create_app; from app.snapshot import build_snapshot; create_app(build_snapshot('sample')); print('App built in SAMPLE mode')"

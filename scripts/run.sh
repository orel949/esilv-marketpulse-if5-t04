#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."

export MARKETPULSE_SOURCE="${1:-yahoo}"
export PYTHONPATH=src
python -m app.dashboard
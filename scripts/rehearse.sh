#!/usr/bin/env bash
# Prepare a repeatable local demo without changing the normal database.
set -euo pipefail
cd "$(dirname "$0")/.."
if [[ ! -x backend/.venv/bin/python || ! -x frontend/node_modules/.bin/next ]]; then
  echo "Install dependencies first with bash scripts/setup.sh" >&2
  exit 1
fi
if [[ $# != 1 ]]; then
  echo "Usage: bash scripts/rehearse.sh /path/to/clip.mp4   or   bash scripts/rehearse.sh --synthetic" >&2
  exit 2
fi
export SITEGUARD_ENGINE=opencv SITEGUARD_STORAGE=local OPENAI_API_KEY="" NEXT_TELEMETRY_DISABLED=1
clip="$1"
if [[ "$clip" == "--synthetic" ]]; then
  backend/.venv/bin/python backend/sample_clip.py
  clip="backend/data/samples/synthetic-ppe-test.avi"
fi
backend/.venv/bin/python backend/preflight.py "$clip"
(cd frontend && npm run build)
echo "Rehearsal complete. Start with bash scripts/start.sh --demo"
echo "Open http://127.0.0.1:3100 and confirm the Local demo label."
if [[ "$1" == "--synthetic" ]]; then
  echo "Choose Try synthetic reel → Run sample analysis. Review any flagged frames in Risk timeline."
else
  echo "Select $clip in Live monitoring → Video upload."
fi

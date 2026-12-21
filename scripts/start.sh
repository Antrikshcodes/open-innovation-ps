#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."

if [[ ! -x backend/.venv/bin/python || ! -x frontend/node_modules/.bin/next ]]; then
  echo "Run bash scripts/setup.sh first." >&2
  exit 1
fi
web_mode=dev
if [[ "${1:-}" == "--demo" ]]; then
  if [[ ! -f frontend/.next/BUILD_ID ]]; then
    echo "Run (cd frontend && npm run build) before the presentation." >&2
    exit 1
  fi
  web_mode=start
  umask 077
  mkdir -p backend/data/demos
  export SITEGUARD_DATA
  SITEGUARD_DATA="$(mktemp -d "$PWD/backend/data/demos/session.XXXXXXXX")"
  export SITEGUARD_STORAGE=local SITEGUARD_DEMO=1 SITEGUARD_ENGINE=opencv OPENAI_API_KEY="" NEXT_TELEMETRY_DISABLED=1
  echo "Isolated local rehearsal. Records stay in $SITEGUARD_DATA"
elif [[ $# != 0 ]]; then
  echo "Usage: bash scripts/start.sh [--demo]" >&2
  exit 2
fi
api_pid=""
web_pid=""
cleanup() {
  for pid in "$web_pid" "$api_pid"; do
    if [[ -n "$pid" ]]; then
      kill "$pid" 2>/dev/null || true
      wait "$pid" 2>/dev/null || true
    fi
  done
}
trap cleanup EXIT
trap 'exit 130' INT TERM
(cd backend && exec .venv/bin/python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --ws-max-size 2000000 --ws-max-queue 2 --ws-per-message-deflate false) &
api_pid=$!
(cd frontend && exec node_modules/.bin/next "$web_mode" --hostname 127.0.0.1 --port 3000) &
web_pid=$!
echo "Open http://127.0.0.1:3000 when ready. Press Ctrl+C to stop both services."
while kill -0 "$api_pid" 2>/dev/null && kill -0 "$web_pid" 2>/dev/null; do
  sleep 1
done
echo "A service exited. Check the messages above." >&2
exit 1

#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."

if [[ ! -x backend/.venv/bin/python || ! -x frontend/node_modules/.bin/next ]]; then
  echo "Run bash scripts/setup.sh first." >&2
  exit 1
fi
# Native filesystem event streams can be unavailable in restricted macOS sessions.
web_args=(dev --webpack)
api_port=8000
web_port=3000
export SITEGUARD_DEMO=0
if [[ "${1:-}" == "--demo" ]]; then
  if [[ ! -f frontend/.next/BUILD_ID ]]; then
    echo "Run (cd frontend && npm run build) before the presentation." >&2
    exit 1
  fi
  web_args=(start)
  umask 077
  web_port=3100
  api_port=8100
  export SITEGUARD_ORIGINS="http://127.0.0.1:3100,http://localhost:3100"
  export SITEGUARD_STORAGE=local SITEGUARD_DEMO=1 SITEGUARD_ENGINE=opencv OPENAI_API_KEY="" NEXT_TELEMETRY_DISABLED=1
  echo "Isolated local rehearsal. Records stay in backend/data/demos"
elif [[ $# != 0 ]]; then
  echo "Usage: bash scripts/start.sh [--demo]" >&2
  exit 2
else
  export WATCHPACK_POLLING="${WATCHPACK_POLLING:-1200}"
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
(cd backend && exec .venv/bin/python -m uvicorn app.main:app --host 127.0.0.1 --port "$api_port" --ws-max-size 2000000 --ws-max-queue 2 --ws-per-message-deflate false) &
api_pid=$!
(cd frontend && exec node_modules/.bin/next "${web_args[@]}" --hostname 127.0.0.1 --port "$web_port") &
web_pid=$!
echo "Open http://127.0.0.1:$web_port when ready. Press Ctrl+C to stop both services."
while kill -0 "$api_pid" 2>/dev/null && kill -0 "$web_pid" 2>/dev/null; do
  sleep 1
done
echo "A service exited. Check the messages above." >&2
exit 1

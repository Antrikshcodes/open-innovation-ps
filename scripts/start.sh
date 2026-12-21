#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."

if [[ ! -x backend/.venv/bin/python || ! -x frontend/node_modules/.bin/next ]]; then
  echo "Run bash scripts/setup.sh first." >&2
  exit 1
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
(cd backend && exec .venv/bin/python -m uvicorn app.main:app --host 127.0.0.1 --port 8000) &
api_pid=$!
(cd frontend && exec node_modules/.bin/next dev --hostname 127.0.0.1 --port 3000) &
web_pid=$!
echo "Open http://127.0.0.1:3000 when ready. Press Ctrl+C to stop both services."
while kill -0 "$api_pid" 2>/dev/null && kill -0 "$web_pid" 2>/dev/null; do
  sleep 1
done
echo "A service exited. Check the messages above." >&2
exit 1

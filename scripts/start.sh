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
mode="${1:-}"
if [[ $# -gt 1 || ( "$mode" != "" && "$mode" != "--demo" && "$mode" != "--pitch" ) ]]; then
  echo "Usage: bash scripts/start.sh [--demo|--pitch]" >&2
  exit 2
fi
if [[ "$mode" == "--demo" || "$mode" == "--pitch" ]]; then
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

else
  export WATCHPACK_POLLING="${WATCHPACK_POLLING:-1200}"
fi
# Do not attach the demo console to a service left over from a different run.
backend/.venv/bin/python - "$api_port" "$web_port" <<'PY'
import socket
import sys
for port in sys.argv[1:]:
    with socket.socket() as listener:
        listener.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        try:
            listener.bind(("127.0.0.1", int(port)))
            listener.listen()
        except OSError as exc:
            raise SystemExit(f"Port {port} unavailable or already in use. Stop the previous launcher first. ({exc})")
PY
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
(cd backend && exec .venv/bin/python -m uvicorn app.main:app --host 127.0.0.1 --port "$api_port" --no-access-log --ws-max-size 2000000 --ws-max-queue 2 --ws-per-message-deflate false) &
api_pid=$!
(cd frontend && exec node_modules/.bin/next "${web_args[@]}" --hostname 127.0.0.1 --port "$web_port") &
web_pid=$!
if [[ "$mode" == "--pitch" ]]; then
  echo "Checking both services, sample and model…"
  for ((attempt=0; attempt<45; attempt++)); do
    if ! kill -0 "$api_pid" 2>/dev/null || ! kill -0 "$web_pid" 2>/dev/null; then
      echo "Startup interrupted. Check the service output above." >&2
      exit 1
    fi
    if curl -fs --noproxy '*' --max-time 2 "http://127.0.0.1:$api_port/health" -o /dev/null &&
       curl -fs --noproxy '*' --max-time 2 "http://127.0.0.1:$web_port/" -o /dev/null; then
      break
    fi
    sleep 1
  done
  bash scripts/check.sh --pitch
  echo "Ready. Press Ctrl+C to stop both services."
else
  echo "Open http://127.0.0.1:$web_port when ready. Press Ctrl+C to stop both services."
fi
while kill -0 "$api_pid" 2>/dev/null && kill -0 "$web_pid" 2>/dev/null; do
  sleep 1
done
echo "A service exited. Check the messages above." >&2
exit 1

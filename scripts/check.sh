#!/usr/bin/env bash
# --pitch also checks workspace state, verifies the reel and loads the local detector.
set -euo pipefail
cd "$(dirname "$0")/.."
web_port=3000
api_port=8000
if [[ $# -gt 1 || ( $# -eq 1 && "$1" != "--demo" && "$1" != "--pitch" ) ]]; then
  echo "Usage: bash scripts/check.sh [--demo|--pitch]" >&2
  exit 2
fi
if [[ "${1:-}" == "--demo" || "${1:-}" == "--pitch" ]]; then
  web_port=3100
  api_port=8100
fi
curl --noproxy '*' --max-time 10 -fsS "http://127.0.0.1:$web_port/" -o /dev/null
echo "Console reachable"
if [[ "${1:-}" == "--pitch" ]]; then
  exec backend/.venv/bin/python backend/pitch_check.py
fi
backend/.venv/bin/python - "$api_port" <<'PY'
import json,sys
from urllib.request import urlopen
def read(path):
    with urlopen("http://127.0.0.1:"+sys.argv[1]+path,timeout=8) as r:
        return json.load(r)
auth=read("/api/auth/status")
print("Storage",auth["storage"])
if not auth["authenticated"]:
    sys.exit("Operator sign-in required. Check the model in Settings after signing in.")
data=read("/health")
print("API",data["status"],"· model",data["model"]["state"],"· selected device",data["model"]["device"])
if data["demo"] != (sys.argv[1]=="8100"):
    sys.exit("Unexpected workspace. Check the startup command.")
print("Rehearsal workspace" if data.get("demo") else "Normal workspace")
if data["model"]["state"] not in ("installed","ready"):
    sys.exit("Model unavailable. Check Settings.")
print("For a separate inference check run (cd backend && .venv/bin/python preflight.py)")
PY

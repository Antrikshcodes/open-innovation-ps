#!/usr/bin/env bash
# Check the running local stack without reading or creating incident records.
set -euo pipefail
cd "$(dirname "$0")/.."
curl --max-time 10 -fsS http://127.0.0.1:3000/ -o /dev/null
echo "Console reachable"
backend/.venv/bin/python - <<'PY'
import json,sys
from urllib.request import urlopen
def read(path):
    with urlopen("http://127.0.0.1:8000"+path,timeout=8) as r:
        return json.load(r)
auth=read("/api/auth/status")
print("Storage",auth["storage"])
if not auth["authenticated"]:
    sys.exit("Operator sign-in required. Check the model in Settings after signing in.")
data=read("/health")
print("API",data["status"],"· model",data["model"]["state"],"· selected device",data["model"]["device"])
print("Rehearsal workspace" if data.get("demo") else "Normal workspace")
if data["model"]["state"] not in ("installed","ready"):
    sys.exit("Model unavailable. Check Settings.")
print("For a separate inference check run (cd backend && .venv/bin/python preflight.py)")
PY

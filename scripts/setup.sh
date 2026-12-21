#!/usr/bin/env bash
# Run from any directory. Keep the local operator's existing configuration.
set -euo pipefail
cd "$(dirname "$0")/.."

for tool in uv node npm; do
  if ! command -v "$tool" >/dev/null; then
    echo "Missing $tool. Install Node.js 22 or 24 and uv, then try again." >&2
    exit 1
  fi
done
node -e 'if (Number(process.versions.node.split(".")[0]) < 22) { console.error("Use Node.js 22 or newer."); process.exit(1) }'
if [[ ! -e .env ]]; then
  cp .env.example .env
fi

(
  cd backend
  if [[ ! -x .venv/bin/python ]]; then
    uv venv --python 3.12 .venv
  fi
  uv pip install --python .venv/bin/python -r requirements.txt
  .venv/bin/python download_model.py
)
(cd frontend && npm ci)
echo "Setup complete. Run bash scripts/start.sh"

#!/usr/bin/env bash
# One command to run the app locally with seeded demo data:
#   ./run.sh
# Needs only python3 (3.10+). Creates .venv, installs requirements, seeds
# SQLite on first start, serves http://localhost:8080.
set -euo pipefail
cd "$(dirname "$0")"

# Optional local settings (LLM keys etc). The app runs without this file.
if [ -f .env ]; then set -a; . ./.env; set +a; fi

if [ ! -d .venv ]; then
  python3 -m venv .venv
  .venv/bin/pip install --quiet --upgrade pip
fi
.venv/bin/pip install --quiet -r requirements.txt
# Snowflake is optional and off by default; its driver is only installed when asked for.
if [ "${DATA_BACKEND:-sqlite}" = "snowflake" ]; then
  .venv/bin/pip install --quiet -r requirements-snowflake.txt
fi

PORT="${PORT:-8080}"
echo "Starting on http://localhost:${PORT}  (walkthrough: http://localhost:${PORT}/walkthrough)"
exec .venv/bin/uvicorn app.main:app --host 0.0.0.0 --port "$PORT"

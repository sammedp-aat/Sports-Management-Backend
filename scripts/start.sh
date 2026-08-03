#!/usr/bin/env bash
# ============================================================
#  start.sh — start the development environment
#
#  Placeholder. Adapt once infrastructure + app are live.
# ============================================================

set -euo pipefail

echo "==> Starting infrastructure (PostgreSQL + Redis)"
docker compose up -d

echo "==> Activating virtual environment"
if [ -d ".venv" ]; then
  # shellcheck disable=SC1091
  source .venv/bin/activate
fi

echo "==> Running Django development server"
python manage.py runserver 0.0.0.0:8000

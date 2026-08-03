#!/usr/bin/env bash
# ============================================================
#  entrypoint.sh — container startup script (production)
#
#  Placeholder. Runs DB migration + collectstatic before
#  handing over to the main process (gunicorn).
#
#  Note: keep this file with LF line endings (git autocrlf off).
# ============================================================

set -euo pipefail

echo "==> Waiting for database connection"
python manage.py wait_for_db 2>/dev/null || echo "    (wait_for_db command not implemented yet — continuing)"

echo "==> Applying database migrations"
python manage.py migrate --noinput

echo "==> Collecting static files"
python manage.py collectstatic --noinput

echo "==> Starting application"
exec "$@"

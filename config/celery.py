# ============================================================
#  config/celery.py
#
#  Celery application bootstrap. The app is imported in
#  `config/__init__.py` so it is loaded as soon as Django starts,
#  letting application modules use `@shared_task`.
#
#  Run the worker (development):
#      celery -A config worker -l INFO
#  Run the beat scheduler (for periodic tasks):
#      celery -A config beat -l INFO
# ============================================================

import os

from celery import Celery

# Use the same settings module as Django so Celery reads
# CELERY_* configuration from config/settings/*.
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings.local")

app = Celery("sports_management")

# Load config from Django settings using the `CELERY` namespace
# (i.e. settings already prefixed with CELERY_ in base.py).
app.config_from_object("django.conf:settings", namespace="CELERY")

# Discover `tasks` modules inside each installed app automatically.
app.autodiscover_tasks()


@app.task(bind=True)
def debug_task(self):
    """Diagnostic task used to verify the worker is running."""
    print(f"Request: {self.request!r}")
# ============================================================
#  config package
#
#  This is the Django project package. It contains the settings
#  module, URL routing, and both WSGI/ASGI entrypoints plus the
#  Celery application.
#
#  Importing the Celery app here guarantees that `celery_app` is
#  loaded when Django starts, which is required for the
#  `--app config` CLI flag and for `@shared_task` decorators in
#  application modules.
# ============================================================

from .celery import app as celery_app

__all__ = ("celery_app",)

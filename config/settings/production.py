# ============================================================
#  config/settings/production.py
#
#  Settings for the production environment.
#  Inherits everything from base.py and applies strict,
#  security-first overrides.
# ============================================================

import os

from .base import *  # noqa: F401,F403
from .base import BASE_DIR, INSTALLED_APPS, MIDDLEWARE  # noqa: F401

# Production never runs in debug mode.
DEBUG = False

# Explicit allow-list is REQUIRED. Example:
#   DJANGO_ALLOWED_HOSTS=api.example.com,www.example.com
ALLOWED_HOSTS = [
    host.strip()
    for host in os.environ.get("DJANGO_ALLOWED_HOSTS", "").split(",")
    if host.strip()
]

# ------------------------------------------------------------------
# Security hardening
# ------------------------------------------------------------------

SECURE_SSL_REDIRECT = os.environ.get("DJANGO_SECURE_SSL_REDIRECT", "true").lower() in {
    "true",
    "1",
}
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
SECURE_HSTS_SECONDS = 60 * 60 * 24 * 365  # 1 year
SECURE_HSTS_INCLUDE_SUBDOMAINS = True
SECURE_HSTS_PRELOAD = True
X_FRAME_OPTIONS = "DENY"

# ------------------------------------------------------------------
# Static files — served by the web server (nginx) in production.
# Run `python manage.py collectstatic --noinput` in the deploy step.
# ------------------------------------------------------------------

STATIC_ROOT = BASE_DIR / "staticfiles"

# ------------------------------------------------------------------
# Logging — structured output for containerized environments.
# ------------------------------------------------------------------

LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {
        "verbose": {
            "format": "[{asctime}] {levelname} {name} {message}",
            "style": "{",
        },
    },
    "handlers": {
        "console": {"class": "logging.StreamHandler", "formatter": "verbose"},
    },
    "root": {"handlers": ["console"], "level": os.environ.get("DJANGO_LOG_LEVEL", "INFO")},
    "loggers": {
        "django": {"handlers": ["console"], "level": "INFO", "propagate": False},
        "celery": {"handlers": ["console"], "level": "INFO", "propagate": False},
    },
}

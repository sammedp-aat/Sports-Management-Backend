# ============================================================
#  config/settings/local.py
#
#  Settings for local development only.
#  Inherits everything from base.py and loosens restrictions
#  that would otherwise slow down the inner dev loop.
# ============================================================

import os

from .base import *  # noqa: F401,F403
from .base import BASE_DIR, DEBUG, INSTALLED_APPS, MIDDLEWARE  # noqa: F401

# Debug on + full host access during development.
DEBUG = True
ALLOWED_HOSTS = ["*"]

# ------------------------------------------------------------------
# Email — dev backend prints messages to the console instead of
# sending them, so password-reset / verification flows can be tested
# without a mail server. Override EMAIL_BACKEND via env in production.
# ------------------------------------------------------------------

EMAIL_BACKEND = os.environ.get(
    "EMAIL_BACKEND", "django.core.mail.backends.console.EmailBackend"
)

# ------------------------------------------------------------------
# Additional apps only used in local development (e.g. testing tools).
# ------------------------------------------------------------------

# INSTALLED_APPS += ["debug_toolbar"]  # [FUTURE] uncomment once installed

# ------------------------------------------------------------------
# SQL logging (optional — uncomment to see every query in the console)
# ------------------------------------------------------------------

# LOGGING = {
#     "version": 1,
#     "disable_existing_loggers": False,
#     "handlers": {"console": {"class": "logging.StreamHandler"}},
#     "loggers": {"django.db.backends": {"handlers": ["console"], "level": "DEBUG"}},
# }

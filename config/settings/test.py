# ============================================================
#  config/settings/test.py
#
#  Settings used by Pytest (see `DJANGO_SETTINGS_MODULE` in
#  pyproject.toml). Overrides the DATABASE config so tests run
#  against a fast, disposable in-memory database instead of the
#  real PostgreSQL instance.
# ============================================================

from .base import *  # noqa: F401,F403
from .base import BASE_DIR  # noqa: F401

# ------------------------------------------------------------------
# Fast, isolated test database.
# ------------------------------------------------------------------

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": BASE_DIR / "test_db.sqlite3",
    }
}

# Disable password hashing to speed up tests that create users.
PASSWORD_HASHERS = ["django.contrib.auth.hashers.MD5PasswordHasher"]

# Never send real emails during tests.
EMAIL_BACKEND = "django.core.mail.backends.locmem.EmailBackend"

# Celery tasks run synchronously (eager) during tests.
CELERY_TASK_ALWAYS_EAGER = True
CELERY_TASK_EAGER_PROPAGATES = True

# Turn off cache during tests (each test sees a fresh state).
CACHES = {
    "default": {
        "BACKEND": "django.core.cache.backends.locmem.LocMemCache",
        "LOCATION": "unique-snowflake",
    }
}

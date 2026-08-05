# ============================================================
#  config/settings/base.py
#
#  Shared, environment-agnostic settings. Imported by local.py,
#  production.py and test.py. Environment variables are loaded
#  via python-dotenv and accessed through `os.environ`.
# ============================================================

import os
from datetime import timedelta
from pathlib import Path

from django.core.exceptions import ImproperlyConfigured

# Load environment variables from a `.env` file at the project root.
# python-dotenv does NOT overwrite variables that already exist in
# the process environment, which keeps Docker / CI overrides working.
from dotenv import load_dotenv

load_dotenv()

# ------------------------------------------------------------------
# Paths
# ------------------------------------------------------------------

# BASE_DIR -> the project root (two levels up from this file):
#   config/settings/base.py -> BASE_DIR
BASE_DIR = Path(__file__).resolve().parent.parent.parent

# ------------------------------------------------------------------
# Core Django settings
# ------------------------------------------------------------------

# SECURITY WARNING: keep the secret key secret in production.
# Never hardcode it — always inject via DJANGO_SECRET_KEY.
SECRET_KEY = os.environ.get("DJANGO_SECRET_KEY", "insecure-development-key")

# SECURITY WARNING: never run with debug=True in production.
DEBUG = os.environ.get("DJANGO_DEBUG", "true").lower() in {"true", "1", "yes"}

ALLOWED_HOSTS = [
    host.strip()
    for host in os.environ.get("DJANGO_ALLOWED_HOSTS", "localhost,127.0.0.1").split(",")
    if host.strip()
]

# ------------------------------------------------------------------
# Installed applications
# ------------------------------------------------------------------

DJANGO_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
]

THIRD_PARTY_APPS = [
    "rest_framework",        # Django REST Framework
    "rest_framework_simplejwt.token_blacklist",  # JWT refresh-token blacklisting
    "corsheaders",           # CORS headers for cross-origin clients
    "django_filters",        # Filtering for list endpoints
    "drf_spectacular",       # OpenAPI schema + Swagger UI
]

# First-party applications (bounded contexts).
# IMPORTANT: `users` must contain the custom User model; set
# AUTH_USER_MODEL below once the model is created.
LOCAL_APPS = [
    "apps.common",
    "apps.users",
    "apps.teams",
    "apps.players",
    "apps.matches",
    "apps.venues",
    "apps.training",
    # "apps.ai",  # [FUTURE] enable when AI integrations are built
]

INSTALLED_APPS = DJANGO_APPS + THIRD_PARTY_APPS + LOCAL_APPS

# ------------------------------------------------------------------
# Middleware
# ------------------------------------------------------------------

MIDDLEWARE = [
    "corsheaders.middleware.CorsMiddleware",  # must be high up, before CommonMiddleware
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "config.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

# ------------------------------------------------------------------
# Database / Auth / Internationalization
# ------------------------------------------------------------------

# ------------------------------------------------------------------
# PostgreSQL connection — read STRICTLY from environment variables.
#
# No hardcoded credentials: every value (DB name, user, password,
# host, port) must come from the environment. Missing variables fail
# fast with a clear error instead of silently falling back to a
# default, so misconfiguration is caught at startup, not at runtime.
# ------------------------------------------------------------------

_REQUIRED_DB_ENV_VARS = (
    "POSTGRES_DB",
    "POSTGRES_USER",
    "POSTGRES_PASSWORD",
    "POSTGRES_HOST",
    "POSTGRES_PORT",
)

_missing_db_env_vars = [var for var in _REQUIRED_DB_ENV_VARS if not os.environ.get(var)]
if _missing_db_env_vars:
    raise ImproperlyConfigured(
        "Missing required database environment variables: "
        + ", ".join(_missing_db_env_vars)
    )

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": os.environ["POSTGRES_DB"],
        "USER": os.environ["POSTGRES_USER"],
        "PASSWORD": os.environ["POSTGRES_PASSWORD"],
        "HOST": os.environ["POSTGRES_HOST"],
        "PORT": os.environ["POSTGRES_PORT"],
        # Production-grade connection settings.
        "CONN_MAX_AGE": int(os.environ.get("DB_CONN_MAX_AGE", "60")),
        "CONN_HEALTH_CHECKS": True,
    }
}

# Use the custom User model from the users app.
# NOTE: uncomment once `apps/users/models.py` defines `User`.
AUTH_USER_MODEL = "users.User"

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

LANGUAGE_CODE = "en-us"
TIME_ZONE = "UTC"
USE_I18N = True
USE_TZ = True

# ------------------------------------------------------------------
# Static & media files
# ------------------------------------------------------------------

STATIC_URL = "static/"
STATIC_ROOT = BASE_DIR / "staticfiles"
MEDIA_URL = "media/"
MEDIA_ROOT = BASE_DIR / "media"

# Django 4.2+ default primary key type.
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# ------------------------------------------------------------------
# Django REST Framework
# ------------------------------------------------------------------

REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": (
        # JWT authentication via djangorestframework-simplejwt.
        "rest_framework_simplejwt.authentication.JWTAuthentication",
    ),
    "DEFAULT_PERMISSION_CLASSES": (
        # Everything is private by default; open up explicitly.
        "rest_framework.permissions.IsAuthenticated",
    ),
    "DEFAULT_FILTER_BACKENDS": ("django_filters.rest_framework.DjangoFilterBackend",),
    "DEFAULT_PAGINATION_CLASS": "rest_framework.pagination.PageNumberPagination",
    "PAGE_SIZE": 20,
    # Rate limiting. "resend_verification" throttles how often a user may
    # request a new verification email (keyed per authenticated user).
    "DEFAULT_THROTTLE_RATES": {
        "resend_verification": os.environ.get("RESEND_VERIFICATION_RATE", "3/hour"),
    },
    # OpenAPI schema generator.
    "DEFAULT_SCHEMA_CLASS": "drf_spectacular.openapi.AutoSchema",
    # Versioning strategy.
    "DEFAULT_VERSIONING_CLASS": "rest_framework.versioning.URLPathVersioning",
    "DEFAULT_VERSION": "v1",
    "ALLOWED_VERSIONS": ["v1"],
}

# ------------------------------------------------------------------
# SimpleJWT — configuration (tunable via .env)
# ------------------------------------------------------------------

SIMPLE_JWT = {
    "ACCESS_TOKEN_LIFETIME": timedelta(
        minutes=int(os.environ.get("JWT_ACCESS_TOKEN_LIFETIME_MINUTES", "60"))
    ),
    "REFRESH_TOKEN_LIFETIME": timedelta(
        days=int(os.environ.get("JWT_REFRESH_TOKEN_LIFETIME_DAYS", "7"))
    ),
    "ALGORITHM": "HS256",
    "AUTH_HEADER_TYPES": ("Bearer",),
}

# ------------------------------------------------------------------
# CORS
# ------------------------------------------------------------------

CORS_ALLOWED_ORIGINS = [
    origin.strip()
    for origin in os.environ.get(
        "DJANGO_CORS_ALLOWED_ORIGINS", "http://localhost:3000,http://localhost:5173"
    ).split(",")
    if origin.strip()
]
CORS_ALLOW_CREDENTIALS = True

# ------------------------------------------------------------------
# drf-spectacular — OpenAPI / Swagger
# ------------------------------------------------------------------

SPECTACULAR_SETTINGS = {
    "TITLE": "Sports Management API",
    "DESCRIPTION": "REST API for teams, players, matches, venues and training.",
    "VERSION": "1.0.0",
    "SERVE_INCLUDE_SCHEMA": False,
    "COMPONENT_SPLIT_REQUEST": True,
}

# ------------------------------------------------------------------
# Redis (shared by Celery and future cache / vector store)
# ------------------------------------------------------------------

REDIS_URL = os.environ.get("REDIS_URL", "redis://localhost:6379/0")

CACHES = {
    "default": {
        "BACKEND": "django.core.cache.backends.redis.RedisCache",
        "LOCATION": REDIS_URL,
    }
}

# ------------------------------------------------------------------
# Celery — async task queue
# ------------------------------------------------------------------

CELERY_BROKER_URL = os.environ.get("CELERY_BROKER_URL", REDIS_URL)
CELERY_RESULT_BACKEND = os.environ.get("CELERY_RESULT_BACKEND", REDIS_URL)
CELERY_ACCEPT_CONTENT = ["json"]
CELERY_TASK_SERIALIZER = "json"
CELERY_RESULT_SERIALIZER = "json"
CELERY_TIMEZONE = TIME_ZONE
CELERY_TASK_TRACK_STARTED = True
CELERY_TASK_TIME_LIMIT = 30 * 60
CELERY_BROKER_CONNECTION_RETRY_ON_STARTUP = True

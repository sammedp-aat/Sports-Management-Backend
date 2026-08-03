# ============================================================
#  Django application configuration for users.
# ============================================================

from django.apps import AppConfig


class UsersConfig(AppConfig):
    """Django AppConfig for the users application."""

    # Must match the import path used in INSTALLED_APPS.
    name = "apps.users"
    default_auto_field = "django.db.models.BigAutoField"
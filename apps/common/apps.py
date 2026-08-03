# ============================================================
#  Django application configuration for common.
# ============================================================

from django.apps import AppConfig


class CommonConfig(AppConfig):
    """Django AppConfig for the common application."""

    # Must match the import path used in INSTALLED_APPS.
    name = "apps.common"
    default_auto_field = "django.db.models.BigAutoField"
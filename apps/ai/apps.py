# ============================================================
#  Django application configuration for ai.
# ============================================================

from django.apps import AppConfig


class AiConfig(AppConfig):
    """Django AppConfig for the ai application."""

    # Must match the import path used in INSTALLED_APPS.
    name = "apps.ai"
    default_auto_field = "django.db.models.BigAutoField"
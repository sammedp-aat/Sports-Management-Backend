# ============================================================
#  Django application configuration for teams.
# ============================================================

from django.apps import AppConfig


class TeamsConfig(AppConfig):
    """Django AppConfig for the teams application."""

    # Must match the import path used in INSTALLED_APPS.
    name = "apps.teams"
    default_auto_field = "django.db.models.BigAutoField"
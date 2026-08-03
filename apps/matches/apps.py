# ============================================================
#  Django application configuration for matches.
# ============================================================

from django.apps import AppConfig


class MatchesConfig(AppConfig):
    """Django AppConfig for the matches application."""

    # Must match the import path used in INSTALLED_APPS.
    name = "apps.matches"
    default_auto_field = "django.db.models.BigAutoField"
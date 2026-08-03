# ============================================================
#  Django application configuration for players.
# ============================================================

from django.apps import AppConfig


class PlayersConfig(AppConfig):
    """Django AppConfig for the players application."""

    # Must match the import path used in INSTALLED_APPS.
    name = "apps.players"
    default_auto_field = "django.db.models.BigAutoField"
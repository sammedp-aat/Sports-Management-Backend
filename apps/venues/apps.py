# ============================================================
#  Django application configuration for venues.
# ============================================================

from django.apps import AppConfig


class VenuesConfig(AppConfig):
    """Django AppConfig for the venues application."""

    # Must match the import path used in INSTALLED_APPS.
    name = "apps.venues"
    default_auto_field = "django.db.models.BigAutoField"
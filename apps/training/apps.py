# ============================================================
#  Django application configuration for training.
# ============================================================

from django.apps import AppConfig


class TrainingConfig(AppConfig):
    """Django AppConfig for the training application."""

    # Must match the import path used in INSTALLED_APPS.
    name = "apps.training"
    default_auto_field = "django.db.models.BigAutoField"
# ============================================================
#  Domain models for users.
#
#  [FUTURE] Define Django models (domain entities) here.
#  Keep models thin â€” business rules belong in services.py.
# ============================================================

from django.contrib.auth.models import AbstractUser
from django.db import models

from apps.users.managers import UserManager


class User(AbstractUser):
    """
    Custom User model that uses email as the unique identifier.
    """

    username = None

    email = models.EmailField(
        unique=True,
        db_index=True,
    )

    first_name = models.CharField(max_length=150)
    last_name = models.CharField(max_length=150)

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = []

    objects = UserManager()

    class Meta:
        db_table = "users"
        ordering = ["id"]

    def __str__(self) -> str:
        return self.email
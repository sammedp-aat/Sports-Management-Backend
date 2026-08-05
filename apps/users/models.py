# ============================================================
#  Domain models for users.
#
#  [FUTURE] Define Django models (domain entities) here.
#  Keep models thin â€” business rules belong in services.py.
# ============================================================

from django.contrib.auth.models import AbstractUser
from django.db import models

from apps.users.managers import UserManager


class Role(models.Model):
    """Functional role used for authorization (admin / coach / player)."""

    class Kind(models.TextChoices):
        """Canonical role codenames used across the codebase."""

        ADMIN = "admin", "Admin"
        COACH = "coach", "Coach"
        PLAYER = "player", "Player"

    name = models.CharField(max_length=50, unique=True)
    codename = models.CharField(
        max_length=50,
        unique=True,
        choices=Kind.choices,
    )
    description = models.TextField(blank=True)

    class Meta:
        """Role table options."""

        db_table = "roles"
        ordering = ["codename"]

    def __str__(self) -> str:
        return self.name


class User(AbstractUser):
    """Custom User model that uses email as the unique identifier."""

    username = None

    email = models.EmailField(
        unique=True,
        db_index=True,
    )

    first_name = models.CharField(max_length=150)
    last_name = models.CharField(max_length=150)

    email_verified = models.BooleanField(
        default=False,
        help_text="Designates whether the user verified their email address.",
    )

    role = models.ForeignKey(
        Role,
        on_delete=models.PROTECT,
        related_name="users",
        null=True,
        blank=True,
        help_text="Functional role used for authorization.",
    )

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = []

    objects = UserManager()

    class Meta:
        """User table options."""

        db_table = "users"
        ordering = ["id"]

    def __str__(self) -> str:
        """Return the email address as the user's human-readable name."""
        return self.email
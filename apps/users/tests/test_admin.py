# ============================================================
#  Tests for the Django admin registration of the User model.
#
#  Run from the project root with:
#      pytest
# ============================================================

import pytest
from django.contrib import admin

from apps.users.admin import UserAdmin, UserAdminCreationForm
from apps.users.models import User

VALID_EMAIL = "admin@example.com"
VALID_PASSWORD = "StrongAdminPass123!"


def creation_form_data(**overrides: object) -> dict:
    """Return valid data for the admin user creation form."""
    data = {
        "email": VALID_EMAIL,
        "first_name": "Admin",
        "last_name": "User",
        "password1": VALID_PASSWORD,
        "password2": VALID_PASSWORD,
    }
    data.update(overrides)
    return data


@pytest.mark.django_db
def test_user_model_registered_in_admin_site() -> None:
    """The custom User model is registered with the email-first UserAdmin."""
    model_admin = admin.site._registry.get(User)

    assert model_admin is not None, "User is not registered in the admin site"
    assert isinstance(model_admin, UserAdmin)


@pytest.mark.django_db
def test_admin_creation_form_creates_user_with_hashed_password() -> None:
    """The admin creation form creates a user whose password is hashed."""
    form = UserAdminCreationForm(data=creation_form_data())

    assert form.is_valid(), form.errors
    user = form.save()
    user.refresh_from_db()

    assert user.email == VALID_EMAIL
    assert user.first_name == "Admin"
    assert user.last_name == "User"
    assert user.check_password(VALID_PASSWORD)
    assert user.password != VALID_PASSWORD
    assert not user.is_staff


@pytest.mark.django_db
def test_admin_creation_form_rejects_password_mismatch() -> None:
    """Mismatched password confirmation is rejected."""
    form = UserAdminCreationForm(data=creation_form_data(password2="DifferentPass123!"))

    assert not form.is_valid()
    assert "password2" in form.errors


@pytest.mark.django_db
def test_admin_change_form_works_without_username_field() -> None:
    """The change form exposes email (the username field) but not a username."""
    user = User.objects.create_user(
        email=VALID_EMAIL,
        password=VALID_PASSWORD,
        first_name="Admin",
        last_name="User",
    )

    change_form = UserAdmin.form(instance=user)

    assert "email" in change_form.fields
    assert "password" in change_form.fields
    assert "first_name" in change_form.fields
    assert "last_name" in change_form.fields
    assert "username" not in change_form.fields

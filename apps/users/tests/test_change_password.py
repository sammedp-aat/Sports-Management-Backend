# ============================================================
#  Tests for the change-password endpoint (POST /change-password/).
#
#  Run from the project root with:
#      pytest
# ============================================================

import json

import pytest
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import RefreshToken

from apps.users.models import User

CHANGE_PASSWORD_URL = reverse("users:change-password")
LOGIN_URL = reverse("users:login")

VALID_EMAIL = "sam@example.com"
VALID_PASSWORD = "StrongPassword123!"
NEW_PASSWORD = "NewStrongPassword456!"


@pytest.fixture
def api_client() -> APIClient:
    """Return an API client for anonymous (unauthenticated) requests."""
    return APIClient()


@pytest.fixture
def active_user(db) -> User:
    """Create and return an active user."""
    return User.objects.create_user(
        email=VALID_EMAIL,
        password=VALID_PASSWORD,
        first_name="Sam",
        last_name="Developer",
    )


def auth_header(user: User) -> dict:
    """Return an Authorization header for ``user``'s access token."""
    access = RefreshToken.for_user(user).access_token
    return {"HTTP_AUTHORIZATION": f"Bearer {access}"}


def change_password_payload(**overrides: object) -> dict:
    """Return a valid change-password payload with optional overrides."""
    payload = {
        "old_password": VALID_PASSWORD,
        "new_password": NEW_PASSWORD,
        "confirm_password": NEW_PASSWORD,
    }
    payload.update(overrides)
    return payload


def login(client: APIClient, password: str):
    """Attempt a login and return the response."""
    return client.post(
        LOGIN_URL,
        {"email": VALID_EMAIL, "password": password},
        format="json",
    )


@pytest.mark.django_db
def test_change_password_success(api_client: APIClient, active_user: User) -> None:
    """Changing the password rotates credentials for subsequent logins."""
    response = api_client.post(
        CHANGE_PASSWORD_URL,
        change_password_payload(),
        format="json",
        **auth_header(active_user),
    )

    assert response.status_code == status.HTTP_200_OK
    assert response.json() == {"detail": "Password changed successfully."}

    # The old password no longer works; the new one does.
    assert login(api_client, VALID_PASSWORD).status_code == status.HTTP_401_UNAUTHORIZED
    assert login(api_client, NEW_PASSWORD).status_code == status.HTTP_200_OK


@pytest.mark.django_db
def test_change_password_wrong_old_password(api_client: APIClient, active_user: User) -> None:
    """A wrong old password is rejected with a dedicated message."""
    response = api_client.post(
        CHANGE_PASSWORD_URL,
        change_password_payload(old_password="WrongPassword123!"),
        format="json",
        **auth_header(active_user),
    )

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert response.json() == {"detail": "Old password is incorrect."}


@pytest.mark.django_db
def test_change_password_confirmation_mismatch(api_client: APIClient, active_user: User) -> None:
    """A mismatched password confirmation is rejected."""
    response = api_client.post(
        CHANGE_PASSWORD_URL,
        change_password_payload(confirm_password="DifferentPassword789!"),
        format="json",
        **auth_header(active_user),
    )

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert "confirm_password" in response.json()


@pytest.mark.django_db
def test_change_password_rejects_weak_new_password(api_client: APIClient, active_user: User) -> None:
    """A new password that fails Django's validators is rejected."""
    response = api_client.post(
        CHANGE_PASSWORD_URL,
        change_password_payload(new_password="12345678", confirm_password="12345678"),
        format="json",
        **auth_header(active_user),
    )

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert "new_password" in response.json()


@pytest.mark.django_db
def test_change_password_requires_authentication(api_client: APIClient) -> None:
    """Change-password without an access token is rejected."""
    response = api_client.post(
        CHANGE_PASSWORD_URL,
        change_password_payload(),
        format="json",
    )

    assert response.status_code == status.HTTP_401_UNAUTHORIZED


@pytest.mark.django_db
def test_change_password_endpoint_documented_in_openapi(api_client: APIClient) -> None:
    """The change-password endpoint is exposed in the OpenAPI schema."""
    response = api_client.get("/api/schema/?format=json")

    assert response.status_code == status.HTTP_200_OK
    schema = json.loads(response.content)
    assert "/api/v1/auth/change-password/" in schema["paths"]
    change_path = schema["paths"]["/api/v1/auth/change-password/"]

    assert "post" in change_path
    assert change_path["post"]["summary"] == "Change password"
    assert "200" in change_path["post"]["responses"]
    assert "400" in change_path["post"]["responses"]

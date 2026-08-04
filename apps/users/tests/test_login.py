# ============================================================
#  Tests for user login (JWT).
#
#  Run from the project root with:
#      pytest
# ============================================================

import json

import pytest
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import AccessToken, RefreshToken

from apps.users.models import User

LOGIN_URL = reverse("users:login")

VALID_EMAIL = "sam@example.com"
VALID_PASSWORD = "StrongPassword123!"


def login_payload(**overrides: object) -> dict:
    """Return a valid login payload with optional overrides."""
    payload = {"email": VALID_EMAIL, "password": VALID_PASSWORD}
    payload.update(overrides)
    return payload


@pytest.fixture
def api_client() -> APIClient:
    """Return an API client for anonymous (unauthenticated) requests."""
    return APIClient()


@pytest.fixture
def active_user(db) -> User:
    """Create and return an active user for login tests."""
    return User.objects.create_user(
        email=VALID_EMAIL,
        password=VALID_PASSWORD,
        first_name="Sam",
        last_name="Developer",
    )


@pytest.mark.django_db
def test_login_user_success(api_client: APIClient, active_user: User) -> None:
    """Valid credentials return JWT tokens plus the authenticated user."""
    response = api_client.post(LOGIN_URL, login_payload(), format="json")

    assert response.status_code == status.HTTP_200_OK
    body = response.json()
    assert body["access"]
    assert body["refresh"]
    assert body["user"] == {
        "id": active_user.id,
        "email": VALID_EMAIL,
        "first_name": "Sam",
        "last_name": "Developer",
    }
    assert "password" not in body

    # The returned tokens are genuine SimpleJWT tokens bound to this user.
    # (SimpleJWT serializes the pk claim as a string; normalize before
    # comparing. The access token can't be compared byte-for-byte with the
    # one derived from the refresh token because `jti` differs.)
    refresh = RefreshToken(body["refresh"])
    assert int(refresh["user_id"]) == active_user.id

    access = AccessToken(body["access"])
    assert access["token_type"] == "access"
    assert int(access["user_id"]) == active_user.id


@pytest.mark.django_db
def test_login_user_wrong_password(api_client: APIClient, active_user: User) -> None:
    """A wrong password is rejected with a generic error message."""
    response = api_client.post(
        LOGIN_URL,
        login_payload(password="WrongPassword123!"),
        format="json",
    )

    assert response.status_code == status.HTTP_401_UNAUTHORIZED
    assert response.json() == {"detail": "Invalid email or password."}


@pytest.mark.django_db
def test_login_user_unknown_email(api_client: APIClient) -> None:
    """An unknown email returns the same error as a wrong password."""
    response = api_client.post(LOGIN_URL, login_payload(), format="json")

    assert response.status_code == status.HTTP_401_UNAUTHORIZED
    # Identical to the wrong-password response: no user enumeration.
    assert response.json() == {"detail": "Invalid email or password."}


@pytest.mark.django_db
def test_login_user_inactive(api_client: APIClient) -> None:
    """An inactive account is rejected with a dedicated message."""
    User.objects.create_user(
        email=VALID_EMAIL,
        password=VALID_PASSWORD,
        first_name="Inactive",
        last_name="User",
        is_active=False,
    )

    response = api_client.post(LOGIN_URL, login_payload(), format="json")

    assert response.status_code == status.HTTP_401_UNAUTHORIZED
    assert response.json() == {"detail": "User account is inactive."}


@pytest.mark.django_db
def test_login_user_missing_fields(api_client: APIClient) -> None:
    """An empty payload reports every required field as missing."""
    response = api_client.post(LOGIN_URL, {}, format="json")

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    errors = response.json()
    assert "email" in errors
    assert "password" in errors


@pytest.mark.django_db
def test_login_endpoint_documented_in_openapi(api_client: APIClient) -> None:
    """The login endpoint is exposed in the OpenAPI schema."""
    response = api_client.get("/api/schema/?format=json")

    assert response.status_code == status.HTTP_200_OK
    schema = json.loads(response.content)
    assert "/api/v1/auth/login/" in schema["paths"]
    login_path = schema["paths"]["/api/v1/auth/login/"]
    assert "post" in login_path
    assert login_path["post"]["summary"] == "Log in and obtain JWT tokens"

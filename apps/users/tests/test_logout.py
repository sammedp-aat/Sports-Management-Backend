# ============================================================
#  Tests for the logout endpoint (POST /logout/).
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

LOGOUT_URL = reverse("users:logout")
TOKEN_REFRESH_URL = reverse("users:token-refresh")

VALID_EMAIL = "sam@example.com"
VALID_PASSWORD = "StrongPassword123!"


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


@pytest.mark.django_db
def test_logout_blacklists_refresh_token(api_client: APIClient, active_user: User) -> None:
    """A successful logout blacklists the refresh token."""
    refresh = str(RefreshToken.for_user(active_user))

    response = api_client.post(
        LOGOUT_URL,
        {"refresh": refresh},
        format="json",
        **auth_header(active_user),
    )

    assert response.status_code == status.HTTP_200_OK
    assert response.json() == {"detail": "Logged out successfully."}

    # The blacklisted refresh token can no longer mint new access tokens.
    refresh_resp = api_client.post(
        TOKEN_REFRESH_URL,
        {"refresh": refresh},
        format="json",
    )
    assert refresh_resp.status_code == status.HTTP_401_UNAUTHORIZED


@pytest.mark.django_db
def test_logout_invalid_refresh_returns_400(api_client: APIClient, active_user: User) -> None:
    """A malformed refresh token is rejected."""
    response = api_client.post(
        LOGOUT_URL,
        {"refresh": "not-a-valid-token"},
        format="json",
        **auth_header(active_user),
    )

    assert response.status_code == status.HTTP_400_BAD_REQUEST


@pytest.mark.django_db
def test_logout_missing_refresh_returns_400(api_client: APIClient, active_user: User) -> None:
    """An empty payload is rejected as a validation error."""
    response = api_client.post(LOGOUT_URL, {}, format="json", **auth_header(active_user))

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert "refresh" in response.json()


@pytest.mark.django_db
def test_logout_requires_authentication(api_client: APIClient, active_user: User) -> None:
    """Logout without an access token is rejected."""
    refresh = str(RefreshToken.for_user(active_user))

    response = api_client.post(LOGOUT_URL, {"refresh": refresh}, format="json")

    assert response.status_code == status.HTTP_401_UNAUTHORIZED


@pytest.mark.django_db
def test_logout_endpoint_documented_in_openapi(api_client: APIClient) -> None:
    """The logout endpoint is exposed in the OpenAPI schema."""
    response = api_client.get("/api/schema/?format=json")

    assert response.status_code == status.HTTP_200_OK
    schema = json.loads(response.content)
    assert "/api/v1/auth/logout/" in schema["paths"]
    logout_path = schema["paths"]["/api/v1/auth/logout/"]

    assert "post" in logout_path
    assert logout_path["post"]["summary"] == "Logout"
    assert "200" in logout_path["post"]["responses"]
    assert "401" in logout_path["post"]["responses"]

# ============================================================
#  Tests for the token refresh endpoint (POST /token/refresh/).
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


@pytest.mark.django_db
def test_refresh_returns_new_access_token(api_client: APIClient, active_user: User) -> None:
    """A valid refresh token is exchanged for a fresh access token."""
    refresh = str(RefreshToken.for_user(active_user))

    response = api_client.post(TOKEN_REFRESH_URL, {"refresh": refresh}, format="json")

    assert response.status_code == status.HTTP_200_OK
    body = response.json()
    assert body["access"]

    access = AccessToken(body["access"])
    assert access["token_type"] == "access"
    assert int(access["user_id"]) == active_user.id


@pytest.mark.django_db
def test_refresh_invalid_token_returns_401(api_client: APIClient, active_user: User) -> None:
    """A malformed refresh token is rejected."""
    response = api_client.post(
        TOKEN_REFRESH_URL,
        {"refresh": "not-a-valid-token"},
        format="json",
    )

    assert response.status_code == status.HTTP_401_UNAUTHORIZED


@pytest.mark.django_db
def test_refresh_blacklisted_token_returns_401(api_client: APIClient, active_user: User) -> None:
    """A refresh token that was blacklisted via logout is rejected."""
    refresh = RefreshToken.for_user(active_user)
    refresh.blacklist()

    response = api_client.post(TOKEN_REFRESH_URL, {"refresh": str(refresh)}, format="json")

    assert response.status_code == status.HTTP_401_UNAUTHORIZED


@pytest.mark.django_db
def test_refresh_missing_field_returns_400(api_client: APIClient) -> None:
    """An empty payload is rejected as a validation error."""
    response = api_client.post(TOKEN_REFRESH_URL, {}, format="json")

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert "refresh" in response.json()


@pytest.mark.django_db
def test_token_refresh_endpoint_documented_in_openapi(api_client: APIClient) -> None:
    """The refresh endpoint is exposed in the OpenAPI schema."""
    response = api_client.get("/api/schema/?format=json")

    assert response.status_code == status.HTTP_200_OK
    schema = json.loads(response.content)
    assert "/api/v1/auth/token/refresh/" in schema["paths"]
    refresh_path = schema["paths"]["/api/v1/auth/token/refresh/"]

    assert "post" in refresh_path
    assert refresh_path["post"]["summary"] == "Refresh access token"
    assert "200" in refresh_path["post"]["responses"]
    assert "401" in refresh_path["post"]["responses"]

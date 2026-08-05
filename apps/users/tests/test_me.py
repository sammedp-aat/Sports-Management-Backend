# ============================================================
#  Tests for the authenticated "current user" endpoint (GET /me).
#
#  Run from the project root with:
#      pytest
# ============================================================

import json
from datetime import timedelta

import pytest
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import RefreshToken

from apps.users.models import User

ME_URL = reverse("users:me")

VALID_EMAIL = "sam@example.com"
VALID_PASSWORD = "StrongPassword123!"

EXPECTED_FIELDS = {"id", "email", "first_name", "last_name"}


@pytest.fixture
def api_client() -> APIClient:
    """Return an API client for anonymous (unauthenticated) requests."""
    return APIClient()


@pytest.fixture
def active_user(db) -> User:
    """Create and return an active user for the profile tests."""
    return User.objects.create_user(
        email=VALID_EMAIL,
        password=VALID_PASSWORD,
        first_name="Sam",
        last_name="Developer",
    )


def authenticate(client: APIClient, user: User) -> None:
    """Attach a valid bearer access token for ``user`` to the client."""
    access = RefreshToken.for_user(user).access_token
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {access}")


def resolve_schema_ref(schema: dict, schema_ref: dict) -> dict:
    """Resolve a ``$ref`` to the top-level component schema it points to."""
    ref = schema_ref.get("$ref")
    if ref:
        name = ref.rsplit("/", 1)[-1]
        return schema["components"]["schemas"][name]
    return schema_ref


@pytest.mark.django_db
def test_me_authenticated_returns_profile(api_client: APIClient, active_user: User) -> None:
    """An authenticated user gets their own profile back."""
    authenticate(api_client, active_user)

    response = api_client.get(ME_URL)

    assert response.status_code == status.HTTP_200_OK
    assert response.json() == {
        "id": active_user.id,
        "email": VALID_EMAIL,
        "first_name": "Sam",
        "last_name": "Developer",
    }


@pytest.mark.django_db
def test_me_missing_token_returns_401(api_client: APIClient, active_user: User) -> None:
    """A request without an access token is rejected."""
    response = api_client.get(ME_URL)

    assert response.status_code == status.HTTP_401_UNAUTHORIZED


@pytest.mark.django_db
def test_me_invalid_token_returns_401(api_client: APIClient, active_user: User) -> None:
    """A request with a malformed access token is rejected."""
    api_client.credentials(HTTP_AUTHORIZATION="Bearer not-a-valid-token")

    response = api_client.get(ME_URL)

    assert response.status_code == status.HTTP_401_UNAUTHORIZED


@pytest.mark.django_db
def test_me_expired_token_returns_401(api_client: APIClient, active_user: User) -> None:
    """A request with an expired access token is rejected."""
    access = RefreshToken.for_user(active_user).access_token
    access.set_exp(lifetime=timedelta(seconds=-1))

    api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {access}")
    response = api_client.get(ME_URL)

    assert response.status_code == status.HTTP_401_UNAUTHORIZED


@pytest.mark.django_db
def test_me_inactive_user_returns_401(api_client: APIClient) -> None:
    """A token minted for an inactive account is rejected."""
    inactive = User.objects.create_user(
        email="inactive@example.com",
        password=VALID_PASSWORD,
        first_name="Inactive",
        last_name="User",
        is_active=False,
    )
    access = RefreshToken.for_user(inactive).access_token

    api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {access}")
    response = api_client.get(ME_URL)

    assert response.status_code == status.HTTP_401_UNAUTHORIZED


@pytest.mark.django_db
def test_me_response_never_contains_password(api_client: APIClient, active_user: User) -> None:
    """The response never exposes the password or any internal field."""
    authenticate(api_client, active_user)

    response = api_client.get(ME_URL)

    body = response.json()
    assert "password" not in body
    assert "password" not in response.content.decode().lower()


@pytest.mark.django_db
def test_me_response_fields_are_exact(api_client: APIClient, active_user: User) -> None:
    """The response contains exactly the documented profile fields."""
    authenticate(api_client, active_user)

    response = api_client.get(ME_URL)

    assert response.status_code == status.HTTP_200_OK
    assert set(response.json().keys()) == EXPECTED_FIELDS


@pytest.mark.django_db
def test_me_endpoint_documented_in_openapi(api_client: APIClient) -> None:
    """The /me endpoint is documented in OpenAPI with JWT security."""
    response = api_client.get("/api/schema/?format=json")

    assert response.status_code == status.HTTP_200_OK
    schema = json.loads(response.content)
    assert "/api/v1/auth/me/" in schema["paths"]
    me_path = schema["paths"]["/api/v1/auth/me/"]

    assert "get" in me_path
    get_op = me_path["get"]
    assert get_op["summary"] == "Get current user profile"
    assert get_op["security"] == [{"jwtAuth": []}]
    assert "200" in get_op["responses"]
    assert "401" in get_op["responses"]

    # The documented 200 payload exposes only the public profile fields.
    response_schema = get_op["responses"]["200"]["content"]["application/json"]["schema"]
    resolved = resolve_schema_ref(schema, response_schema)
    assert set(resolved["properties"].keys()) == EXPECTED_FIELDS
    assert "password" not in resolved["properties"]

    # The JWT security scheme is defined in the schema components.
    assert "jwtAuth" in schema["components"]["securitySchemes"]

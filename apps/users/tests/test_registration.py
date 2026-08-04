# ============================================================
#  Tests for user registration.
#
#  Run from the project root with:
#      pytest
# ============================================================

import json

import pytest
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient

from apps.users.models import User

REGISTER_URL = reverse("users:register")

VALID_PAYLOAD = {
    "email": "sam@example.com",
    "first_name": "Sam",
    "last_name": "Developer",
    "password": "StrongPass123!",
    "confirm_password": "StrongPass123!",
}


def registration_payload(**overrides: object) -> dict:
    """Return a valid registration payload with optional overrides."""
    payload = dict(VALID_PAYLOAD)
    payload.update(overrides)
    return payload


@pytest.fixture
def api_client() -> APIClient:
    """Return an API client for anonymous (unauthenticated) requests."""
    return APIClient()


@pytest.mark.django_db
def test_register_user_success(api_client: APIClient) -> None:
    """A valid payload creates a user and returns a 201 response."""
    response = api_client.post(REGISTER_URL, VALID_PAYLOAD, format="json")

    assert response.status_code == status.HTTP_201_CREATED
    body = response.json()
    assert body["email"] == VALID_PAYLOAD["email"]
    assert body["first_name"] == VALID_PAYLOAD["first_name"]
    assert body["last_name"] == VALID_PAYLOAD["last_name"]
    assert body["message"] == "User registered successfully."
    assert "password" not in body

    user = User.objects.get(email=VALID_PAYLOAD["email"])
    # The password must be hashed — never stored in plain text.
    assert user.password != VALID_PAYLOAD["password"]
    assert user.check_password(VALID_PAYLOAD["password"])


@pytest.mark.django_db
def test_register_user_duplicate_email(api_client: APIClient) -> None:
    """Registering with an existing email returns a 400 error."""
    User.objects.create_user(
        email=VALID_PAYLOAD["email"],
        password=VALID_PAYLOAD["password"],
        first_name="Existing",
        last_name="User",
    )

    response = api_client.post(REGISTER_URL, VALID_PAYLOAD, format="json")

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    errors = response.json()
    assert "email" in errors
    assert errors["email"] == ["Email already exists."]
    assert User.objects.count() == 1


@pytest.mark.django_db
def test_register_user_password_mismatch(api_client: APIClient) -> None:
    """A mismatched confirmation password returns a 400 error."""
    payload = registration_payload(confirm_password="Different123!")

    response = api_client.post(REGISTER_URL, payload, format="json")

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    errors = response.json()
    assert "confirm_password" in errors
    assert User.objects.count() == 0


@pytest.mark.django_db
def test_register_user_missing_required_fields(api_client: APIClient) -> None:
    """An empty payload reports every required field as missing."""
    response = api_client.post(REGISTER_URL, {}, format="json")

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    errors = response.json()
    for field in ("email", "first_name", "last_name", "password", "confirm_password"):
        assert field in errors
    assert User.objects.count() == 0


@pytest.mark.django_db
def test_register_endpoint_documented_in_openapi(api_client: APIClient) -> None:
    """The registration endpoint is exposed in the OpenAPI schema."""
    response = api_client.get("/api/schema/?format=json")

    assert response.status_code == status.HTTP_200_OK
    # The schema uses the OpenAPI content type, so parse the body directly.
    schema = json.loads(response.content)
    assert "/api/v1/auth/register/" in schema["paths"]
    register_path = schema["paths"]["/api/v1/auth/register/"]
    assert "post" in register_path
    assert register_path["post"]["summary"] == "Register a new user"

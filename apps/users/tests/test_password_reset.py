# ============================================================
#  Tests for forgot-password and reset-password endpoints.
#
#  Run from the project root with:
#      pytest
# ============================================================

import json
import re

import pytest
from django.core import mail
from django.core.mail.backends.locmem import EmailBackend
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient

from apps.users.models import User

FORGOT_PASSWORD_URL = reverse("users:forgot-password")
RESET_PASSWORD_URL = reverse("users:reset-password")
LOGIN_URL = reverse("users:login")

VALID_EMAIL = "sam@example.com"
VALID_PASSWORD = "StrongPassword123!"
NEW_PASSWORD = "NewStrongPassword456!"

FORGOT_RESPONSE = {"detail": "If an account exists, a password reset link has been sent."}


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


@pytest.fixture
def clear_mailbox() -> None:
    """Start each test with an empty email outbox."""
    EmailBackend.outbox = []
    yield


def extract_token(email_body: str) -> str:
    """Pull the reset token out of an emailed link."""
    match = re.search(r"token=([a-zA-Z0-9-]+)", email_body)
    assert match, "No token found in the email body"
    return match.group(1)


def reset_payload(token: str, **overrides: object) -> dict:
    """Return a valid reset-password payload with optional overrides."""
    payload = {
        "email": VALID_EMAIL,
        "token": token,
        "new_password": NEW_PASSWORD,
        "confirm_password": NEW_PASSWORD,
    }
    payload.update(overrides)
    return payload


@pytest.mark.django_db
def test_forgot_password_sends_email_with_token(api_client: APIClient, active_user: User, clear_mailbox) -> None:
    """A registered email receives a reset link containing a token."""
    response = api_client.post(FORGOT_PASSWORD_URL, {"email": VALID_EMAIL}, format="json")

    assert response.status_code == status.HTTP_200_OK
    assert response.json() == FORGOT_RESPONSE
    assert len(mail.outbox) == 1
    assert mail.outbox[0].to == [VALID_EMAIL]
    assert "token=" in mail.outbox[0].body


@pytest.mark.django_db
def test_forgot_password_unknown_email_is_identical(api_client: APIClient, clear_mailbox) -> None:
    """An unregistered email gets the same response and no email is sent."""
    response = api_client.post(
        FORGOT_PASSWORD_URL,
        {"email": "nobody@example.com"},
        format="json",
    )

    assert response.status_code == status.HTTP_200_OK
    assert response.json() == FORGOT_RESPONSE
    assert len(mail.outbox) == 0


@pytest.mark.django_db
def test_forgot_password_missing_email_returns_400(api_client: APIClient) -> None:
    """An empty payload is rejected as a validation error."""
    response = api_client.post(FORGOT_PASSWORD_URL, {}, format="json")

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert "email" in response.json()


@pytest.mark.django_db
def test_reset_password_success(api_client: APIClient, active_user: User, clear_mailbox) -> None:
    """A valid token resets the password and rotates credentials."""
    api_client.post(FORGOT_PASSWORD_URL, {"email": VALID_EMAIL}, format="json")
    token = extract_token(mail.outbox[0].body)

    response = api_client.post(RESET_PASSWORD_URL, reset_payload(token), format="json")

    assert response.status_code == status.HTTP_200_OK
    assert response.json() == {"detail": "Password reset successfully."}

    old_login = api_client.post(
        LOGIN_URL,
        {"email": VALID_EMAIL, "password": VALID_PASSWORD},
        format="json",
    )
    new_login = api_client.post(
        LOGIN_URL,
        {"email": VALID_EMAIL, "password": NEW_PASSWORD},
        format="json",
    )
    assert old_login.status_code == status.HTTP_401_UNAUTHORIZED
    assert new_login.status_code == status.HTTP_200_OK


@pytest.mark.django_db
def test_reset_password_token_is_single_use(api_client: APIClient, active_user: User, clear_mailbox) -> None:
    """Replaying a used reset token is rejected."""
    api_client.post(FORGOT_PASSWORD_URL, {"email": VALID_EMAIL}, format="json")
    token = extract_token(mail.outbox[0].body)

    first = api_client.post(RESET_PASSWORD_URL, reset_payload(token), format="json")
    assert first.status_code == status.HTTP_200_OK

    second = api_client.post(RESET_PASSWORD_URL, reset_payload(token), format="json")
    assert second.status_code == status.HTTP_400_BAD_REQUEST
    assert second.json() == {"detail": "Invalid or expired reset token."}


@pytest.mark.django_db
def test_reset_password_invalid_token_returns_400(api_client: APIClient, active_user: User) -> None:
    """A bogus token is rejected."""
    response = api_client.post(RESET_PASSWORD_URL, reset_payload("bogus-token"), format="json")

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert response.json() == {"detail": "Invalid or expired reset token."}


@pytest.mark.django_db
def test_reset_password_unknown_email_returns_400(api_client: APIClient) -> None:
    """A token for an unregistered email is rejected without leaking state."""
    response = api_client.post(
        RESET_PASSWORD_URL,
        reset_payload("any-token", email="nobody@example.com"),
        format="json",
    )

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert response.json() == {"detail": "Invalid or expired reset token."}


@pytest.mark.django_db
def test_password_reset_endpoints_documented_in_openapi(api_client: APIClient) -> None:
    """Both reset endpoints are exposed in the OpenAPI schema."""
    response = api_client.get("/api/schema/?format=json")

    assert response.status_code == status.HTTP_200_OK
    schema = json.loads(response.content)

    forgot_path = schema["paths"]["/api/v1/auth/forgot-password/"]
    assert forgot_path["post"]["summary"] == "Forgot password"

    reset_path = schema["paths"]["/api/v1/auth/reset-password/"]
    assert reset_path["post"]["summary"] == "Reset password"
    assert "200" in reset_path["post"]["responses"]
    assert "400" in reset_path["post"]["responses"]

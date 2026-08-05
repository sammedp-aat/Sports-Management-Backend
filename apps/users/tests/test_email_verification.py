# ============================================================
#  Tests for email verification (verify + resend endpoints).
#
#  Run from the project root with:
#      pytest
# ============================================================

import json

import pytest
from django.core import mail
from django.core.cache import cache
from django.core.mail.backends.locmem import EmailBackend
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import RefreshToken

from apps.users.models import User
from apps.users.tokens import email_verification_token_generator

VERIFY_URL = reverse("users:verify-email")
RESEND_URL = reverse("users:resend-verification")

VALID_EMAIL = "sam@example.com"
VALID_PASSWORD = "StrongPassword123!"


@pytest.fixture
def api_client() -> APIClient:
    """Return an API client for anonymous (unauthenticated) requests."""
    return APIClient()


@pytest.fixture
def active_user(db) -> User:
    """Create and return an active (but unverified) user."""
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


def auth_header(user: User) -> dict:
    """Return an Authorization header for ``user``'s access token."""
    access = RefreshToken.for_user(user).access_token
    return {"HTTP_AUTHORIZATION": f"Bearer {access}"}


def verification_token(user: User) -> str:
    """Return a fresh verification token for ``user``."""
    return email_verification_token_generator.make_token(user)


@pytest.mark.django_db
def test_verify_email_marks_user_verified(api_client: APIClient, active_user: User) -> None:
    """A valid token marks the user's email as verified."""
    response = api_client.post(
        VERIFY_URL,
        {"email": VALID_EMAIL, "token": verification_token(active_user)},
        format="json",
    )

    assert response.status_code == status.HTTP_200_OK
    assert response.json() == {"detail": "Email verified successfully."}
    active_user.refresh_from_db()
    assert active_user.email_verified is True


@pytest.mark.django_db
def test_verify_email_token_not_replayable(api_client: APIClient, active_user: User) -> None:
    """Replaying a verification token after verification fails."""
    token = verification_token(active_user)

    first = api_client.post(VERIFY_URL, {"email": VALID_EMAIL, "token": token}, format="json")
    assert first.status_code == status.HTTP_200_OK

    second = api_client.post(VERIFY_URL, {"email": VALID_EMAIL, "token": token}, format="json")
    assert second.status_code == status.HTTP_400_BAD_REQUEST


@pytest.mark.django_db
def test_verify_email_already_verified_returns_400(api_client: APIClient, active_user: User) -> None:
    """Verifying an already-verified account is refused."""
    active_user.email_verified = True
    active_user.save(update_fields=["email_verified"])

    response = api_client.post(
        VERIFY_URL,
        {"email": VALID_EMAIL, "token": verification_token(active_user)},
        format="json",
    )

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert response.json() == {"detail": "Email is already verified."}


@pytest.mark.django_db
def test_verify_email_invalid_token_returns_400(api_client: APIClient, active_user: User) -> None:
    """A bogus token is rejected."""
    response = api_client.post(
        VERIFY_URL,
        {"email": VALID_EMAIL, "token": "bogus-token"},
        format="json",
    )

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert response.json() == {"detail": "Invalid or expired verification token."}


@pytest.mark.django_db
def test_resend_verification_sends_email(api_client: APIClient, active_user: User, clear_mailbox) -> None:
    """An unverified user receives a fresh verification email."""
    response = api_client.post(RESEND_URL, {}, format="json", **auth_header(active_user))

    assert response.status_code == status.HTTP_200_OK
    assert response.json() == {"detail": "Verification email sent."}
    assert len(mail.outbox) == 1
    assert mail.outbox[0].to == [VALID_EMAIL]
    assert "token=" in mail.outbox[0].body


@pytest.mark.django_db
def test_resend_verification_already_verified_returns_400(api_client: APIClient, active_user: User) -> None:
    """A verified account cannot request another verification email."""
    active_user.email_verified = True
    active_user.save(update_fields=["email_verified"])

    response = api_client.post(RESEND_URL, {}, format="json", **auth_header(active_user))

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert response.json() == {"detail": "Email is already verified."}


@pytest.mark.django_db
def test_resend_verification_requires_authentication(api_client: APIClient, active_user: User) -> None:
    """Resend without an access token is rejected."""
    response = api_client.post(RESEND_URL, {}, format="json")

    assert response.status_code == status.HTTP_401_UNAUTHORIZED


@pytest.mark.django_db
def test_resend_verification_is_throttled(api_client: APIClient, active_user: User, clear_mailbox) -> None:
    """Repeated resend requests are throttled to prevent abuse."""
    cache.clear()

    for _ in range(3):
        response = api_client.post(RESEND_URL, {}, format="json", **auth_header(active_user))
        assert response.status_code == status.HTTP_200_OK

    response = api_client.post(RESEND_URL, {}, format="json", **auth_header(active_user))
    assert response.status_code == status.HTTP_429_TOO_MANY_REQUESTS


@pytest.mark.django_db
def test_verification_endpoints_documented_in_openapi(api_client: APIClient) -> None:
    """Both verification endpoints are exposed in the OpenAPI schema."""
    response = api_client.get("/api/schema/?format=json")

    assert response.status_code == status.HTTP_200_OK
    schema = json.loads(response.content)

    verify_path = schema["paths"]["/api/v1/auth/verify-email/"]
    assert verify_path["post"]["summary"] == "Verify email address"
    assert "200" in verify_path["post"]["responses"]

    resend_path = schema["paths"]["/api/v1/auth/resend-verification/"]
    assert resend_path["post"]["summary"] == "Resend verification email"
    assert "429" in resend_path["post"]["responses"]

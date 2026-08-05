# ============================================================
#  Application services (write side) for users.
#
#  Orchestrates use cases: validates input through serializers,
#  applies business rules, and persists changes via the ORM.
#  Views call services; services never know about HTTP.
# ============================================================

from urllib.parse import urlencode

from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.tokens import RefreshToken

from apps.users.models import User
from apps.users.selectors import get_user_by_email
from apps.users.tasks import send_password_reset_email, send_verification_email
from apps.users.tokens import (
    default_reset_token_generator,
    email_verification_token_generator,
)


class AuthenticationError(Exception):
    """Raised when a login attempt fails (invalid credentials or inactive account)."""


class UserService:
    """Application services for the users bounded context."""

    @staticmethod
    def register_user(*, validated_data: dict) -> User:
        """Create and persist a new user account.

        Args:
            validated_data: Registration data already validated by
                ``RegistrationSerializer``. Must contain ``email``,
                ``first_name``, ``last_name`` and ``password``.

        Returns:
            The newly created user instance.

        Raises:
            django.db.utils.IntegrityError: If a race condition allows
                two registrations with the same email.

        """
        data = dict(validated_data)
        # ``confirm_password`` is only needed for validation — it must
        # never be persisted.
        data.pop("confirm_password", None)
        password = data.pop("password")

        # ``UserManager.create_user`` normalizes the email, hashes the
        # password with Django's password hashers (never stored in
        # plain text) and saves the user to the database.
        return User.objects.create_user(password=password, **data)

    @staticmethod
    def login_user(*, email: str, password: str) -> dict:
        """Authenticate a user and mint JWT access and refresh tokens.

        Args:
            email: The user's email address.
            password: The user's plain-text password.

        Returns:
            A dict containing the ``user`` instance plus ``access`` and
            ``refresh`` token strings.

        Raises:
            AuthenticationError: If the credentials are invalid or the
                account is inactive.

        """
        user = get_user_by_email(email=email)
        if user is None or not user.check_password(password):
            # One message for both cases so the endpoint never reveals
            # whether a given email address is registered.
            raise AuthenticationError("Invalid email or password.")

        if not user.is_active:
            raise AuthenticationError("User account is inactive.")

        # SimpleJWT derives the access token from the refresh token;
        # ``RefreshToken.for_user`` encodes the user's PK in both.
        refresh = RefreshToken.for_user(user)
        return {
            "user": user,
            "access": str(refresh.access_token),
            "refresh": str(refresh),
        }

    @staticmethod
    def logout_user(*, refresh_token: str) -> None:
        """Blacklist a refresh token so it can no longer be used.

        Args:
            refresh_token: The JWT refresh token string to invalidate.

        Raises:
            AuthenticationError: If the token is malformed, expired or
                already blacklisted.

        """
        try:
            # Parsing runs the blacklist check: an already-blacklisted
            # token raises TokenError right here.
            token = RefreshToken(refresh_token)
            token.blacklist()
        except TokenError as exc:
            raise AuthenticationError(str(exc)) from exc

    @staticmethod
    def change_password(*, user: User, old_password: str, new_password: str) -> None:
        """Verify the old password and rotate to a new one.

        Args:
            user: The authenticated user changing their password.
            old_password: The user's current plain-text password.
            new_password: The new plain-text password (already validated).

        Raises:
            AuthenticationError: If ``old_password`` does not match.

        """
        if not user.check_password(old_password):
            raise AuthenticationError("Old password is incorrect.")
        user.set_password(new_password)
        user.save(update_fields=["password"])

    @staticmethod
    def request_password_reset(*, email: str, reset_url: str) -> None:
        """Issue a password-reset token and queue the reset email.

        If no account matches the email, the method silently returns so
        the endpoint never reveals whether an address is registered.

        Args:
            email: The address to send the reset link to.
            reset_url: Base URL of the reset endpoint (query params added).

        """
        user = get_user_by_email(email=email)
        if user is None:
            return
        token = default_reset_token_generator.make_token(user)
        link = f"{reset_url}?{urlencode({'email': user.email, 'token': token})}"
        send_password_reset_email.delay(email=user.email, reset_url=link)

    @staticmethod
    def reset_password(*, email: str, token: str, new_password: str) -> None:
        """Validate the reset token and set the new password.

        The token's hash embeds the old password hash, so it becomes
        invalid the moment the password is changed — the token is
        effectively single-use.

        Args:
            email: The account email the token was issued for.
            token: The reset token from the email.
            new_password: The new plain-text password (already validated).

        Raises:
            AuthenticationError: If the token is invalid or expired.

        """
        user = get_user_by_email(email=email)
        if user is None or not default_reset_token_generator.check_token(user, token):
            raise AuthenticationError("Invalid or expired reset token.")
        user.set_password(new_password)
        user.save(update_fields=["password"])

    @staticmethod
    def verify_email(*, email: str, token: str) -> User:
        """Mark a user's email as verified using a one-time token.

        Args:
            email: The account email the token was issued for.
            token: The verification token from the email.

        Returns:
            The now-verified user instance.

        Raises:
            AuthenticationError: If the token is invalid/expired or the
                email is already verified.

        """
        user = get_user_by_email(email=email)
        if user is None or not email_verification_token_generator.check_token(
            user, token
        ):
            raise AuthenticationError("Invalid or expired verification token.")
        if user.email_verified:
            raise AuthenticationError("Email is already verified.")
        user.email_verified = True
        user.save(update_fields=["email_verified"])
        return user

    @staticmethod
    def resend_verification_email(*, user: User, verify_url: str) -> None:
        """Issue a fresh verification token and queue the email.

        Args:
            user: The authenticated, as-yet-unverified user.
            verify_url: Base URL of the verify endpoint (query params added).

        Raises:
            AuthenticationError: If the email is already verified.

        """
        if user.email_verified:
            raise AuthenticationError("Email is already verified.")
        token = email_verification_token_generator.make_token(user)
        link = f"{verify_url}?{urlencode({'email': user.email, 'token': token})}"
        send_verification_email.delay(email=user.email, verify_url=link)

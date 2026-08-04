# ============================================================
#  Application services (write side) for users.
#
#  Orchestrates use cases: validates input through serializers,
#  applies business rules, and persists changes via the ORM.
#  Views call services; services never know about HTTP.
# ============================================================

from rest_framework_simplejwt.tokens import RefreshToken

from apps.users.models import User
from apps.users.selectors import get_user_by_email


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

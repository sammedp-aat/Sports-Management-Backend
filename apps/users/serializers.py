# ============================================================
#  DRF serializers for users.
# ============================================================

from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers

from apps.users.models import User
from apps.users.selectors import user_exists_by_email


class RegistrationSerializer(serializers.Serializer):
    """Validate registration input.

    This serializer ONLY validates payloads — it never creates or
    mutates data. Persistence is delegated to ``UserService``.

    Fields:
        email: Unique login identifier.
        first_name: User's given name.
        last_name: User's family name.
        password: Plain-text password (write-only).
        confirm_password: Plain-text confirmation (write-only).
    """

    email = serializers.EmailField()
    first_name = serializers.CharField(max_length=150)
    last_name = serializers.CharField(max_length=150)
    password = serializers.CharField(
        write_only=True,
        min_length=8,
        style={"input_type": "password"},
    )
    confirm_password = serializers.CharField(
        write_only=True,
        style={"input_type": "password"},
    )

    def validate_email(self, value: str) -> str:
        """Reject emails that are already registered to an account."""
        if user_exists_by_email(email=value):
            raise serializers.ValidationError("Email already exists.")
        return value

    def validate(self, attrs: dict) -> dict:
        """Ensure the password confirmation matches the password."""
        if attrs.get("password") != attrs.get("confirm_password"):
            raise serializers.ValidationError({"confirm_password": "Passwords do not match."})
        return attrs


class LoginSerializer(serializers.Serializer):
    """Validate login credentials.

    This serializer ONLY validates that the required fields are present
    and well-formed. Authentication itself is performed by
    ``UserService.login_user`` — never inside the serializer.

    Fields:
        email: The account's email address.
        password: The account's plain-text password (write-only).
    """

    email = serializers.EmailField()
    password = serializers.CharField(
        write_only=True,
        style={"input_type": "password"},
    )


class UserProfileSerializer(serializers.ModelSerializer):
    """Read-only representation of the authenticated user's profile.

    Deliberately exposes only public profile fields. The password hash
    and any other internal model fields are never serialized.
    """

    class Meta:
        """Serializer options: map to the User model, output only public fields."""

        model = User
        fields = ("id", "email", "first_name", "last_name")
        read_only_fields = fields


class LogoutSerializer(serializers.Serializer):
    """Validate logout input.

    Fields:
        refresh: The refresh token to blacklist (write-only).
    """

    refresh = serializers.CharField(write_only=True)


class ChangePasswordSerializer(serializers.Serializer):
    """Validate change-password input.

    This serializer validates the payload shape and runs Django's
    password validators; the old-password check and the password
    rotation itself live in ``UserService.change_password``.

    Fields:
        old_password: The user's current password (write-only).
        new_password: The new password (write-only).
        confirm_password: New-password confirmation (write-only).
    """

    old_password = serializers.CharField(
        write_only=True,
        style={"input_type": "password"},
    )
    new_password = serializers.CharField(
        write_only=True,
        min_length=8,
        style={"input_type": "password"},
    )
    confirm_password = serializers.CharField(
        write_only=True,
        style={"input_type": "password"},
    )

    def validate_new_password(self, value: str) -> str:
        """Run Django's configured password validators on the new password."""
        validate_password(value, user=self.context.get("user"))
        return value

    def validate(self, attrs: dict) -> dict:
        """Ensure the new password and its confirmation match."""
        if attrs.get("new_password") != attrs.get("confirm_password"):
            raise serializers.ValidationError(
                {"confirm_password": "Passwords do not match."}
            )
        return attrs


class ForgotPasswordSerializer(serializers.Serializer):
    """Validate forgot-password input.

    Fields:
        email: The account email a reset link should be sent to.
    """

    email = serializers.EmailField()


class ResetPasswordSerializer(serializers.Serializer):
    """Validate reset-password input.

    Fields:
        email: The account email the token was issued for.
        token: The one-time reset token from the email.
        new_password: The new password (write-only).
        confirm_password: New-password confirmation (write-only).
    """

    email = serializers.EmailField()
    token = serializers.CharField()
    new_password = serializers.CharField(
        write_only=True,
        min_length=8,
        style={"input_type": "password"},
    )
    confirm_password = serializers.CharField(
        write_only=True,
        style={"input_type": "password"},
    )

    def validate_new_password(self, value: str) -> str:
        """Run Django's configured password validators on the new password."""
        validate_password(value)
        return value

    def validate(self, attrs: dict) -> dict:
        """Ensure the new password and its confirmation match."""
        if attrs.get("new_password") != attrs.get("confirm_password"):
            raise serializers.ValidationError(
                {"confirm_password": "Passwords do not match."}
            )
        return attrs


class VerifyEmailSerializer(serializers.Serializer):
    """Validate email-verification input.

    Fields:
        email: The account email the token was issued for.
        token: The one-time verification token from the email.
    """

    email = serializers.EmailField()
    token = serializers.CharField()

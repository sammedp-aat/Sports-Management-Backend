# ============================================================
#  DRF serializers for users.
# ============================================================

from rest_framework import serializers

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

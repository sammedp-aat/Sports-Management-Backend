# ============================================================
#  HTTP interface (views) for users.
#
#  Views are intentionally thin: they parse the request, delegate
#  to services/selectors, and shape the response. Business logic
#  lives in services.py and query logic in selectors.py.
# ============================================================

from django.urls import reverse
from drf_spectacular.utils import (
    OpenApiExample,
    OpenApiResponse,
    extend_schema,
    inline_serializer,
)
from rest_framework import serializers, status
from rest_framework.exceptions import AuthenticationFailed, ValidationError
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView
from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework_simplejwt.serializers import TokenRefreshSerializer
from rest_framework_simplejwt.views import TokenRefreshView

from apps.users.serializers import (
    ChangePasswordSerializer,
    ForgotPasswordSerializer,
    LoginSerializer,
    LogoutSerializer,
    RegistrationSerializer,
    ResetPasswordSerializer,
    UserProfileSerializer,
    VerifyEmailSerializer,
)
from apps.users.services import AuthenticationError, UserService

# Response schema used to document the 201 response in OpenAPI.
RegisterSuccessResponse = inline_serializer(
    name="RegisterSuccessResponse",
    fields={
        "id": serializers.IntegerField(read_only=True),
        "email": serializers.EmailField(read_only=True),
        "first_name": serializers.CharField(read_only=True),
        "last_name": serializers.CharField(read_only=True),
        "message": serializers.CharField(read_only=True),
    },
)

_REGISTER_REQUEST_EXAMPLE = {
    "email": "sam@example.com",
    "first_name": "Sam",
    "last_name": "Developer",
    "password": "StrongPass123!",
    "confirm_password": "StrongPass123!",
}

_REGISTER_RESPONSE_EXAMPLE = {
    "id": 1,
    "email": "sam@example.com",
    "first_name": "Sam",
    "last_name": "Developer",
    "message": "User registered successfully.",
}

# Response schemas used to document the login 200 response in OpenAPI.
LoginUserResponse = inline_serializer(
    name="LoginUserResponse",
    fields={
        "id": serializers.IntegerField(read_only=True),
        "email": serializers.EmailField(read_only=True),
        "first_name": serializers.CharField(read_only=True),
        "last_name": serializers.CharField(read_only=True),
    },
)

LoginSuccessResponse = inline_serializer(
    name="LoginSuccessResponse",
    fields={
        "access": serializers.CharField(read_only=True),
        "refresh": serializers.CharField(read_only=True),
        "user": LoginUserResponse,
    },
)

_LOGIN_REQUEST_EXAMPLE = {
    "email": "sam@example.com",
    "password": "StrongPassword123!",
}

_LOGIN_RESPONSE_EXAMPLE = {
    "access": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
    "refresh": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
    "user": {
        "id": 1,
        "email": "sam@example.com",
        "first_name": "Sam",
        "last_name": "Developer",
    },
}


class RegisterAPIView(APIView):
    """Self-service user registration endpoint."""

    # Registration must be reachable without a session or token.
    authentication_classes: list = []
    permission_classes = [AllowAny]

    @extend_schema(
        summary="Register a new user",
        description=(
            "Creates a user account identified by a unique email address. "
            "The password is hashed before being stored and is never "
            "returned or persisted in plain text."
        ),
        request=RegistrationSerializer,
        responses={
            status.HTTP_201_CREATED: OpenApiResponse(
                response=RegisterSuccessResponse,
                description="User registered successfully.",
            ),
            status.HTTP_400_BAD_REQUEST: OpenApiResponse(
                description=(
                    "Validation error. Field-level errors are returned in "
                    "the response body, e.g. a duplicate email or a "
                    "password confirmation mismatch."
                ),
            ),
        },
        examples=[
            OpenApiExample(
                name="Register request",
                request_only=True,
                value=_REGISTER_REQUEST_EXAMPLE,
            ),
            OpenApiExample(
                name="Register response",
                response_only=True,
                value=_REGISTER_RESPONSE_EXAMPLE,
            ),
        ],
    )
    def post(self, request):
        """Handle a user registration request."""
        serializer = RegistrationSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        user = UserService.register_user(validated_data=serializer.validated_data)

        return Response(
            {
                "id": user.id,
                "email": user.email,
                "first_name": user.first_name,
                "last_name": user.last_name,
                "message": "User registered successfully.",
            },
            status=status.HTTP_201_CREATED,
        )


class LoginAPIView(APIView):
    """JWT login endpoint."""

    # Login must be reachable without a session or token. JWTAuthentication is
    # listed only so DRF can emit a WWW-Authenticate header (keeping failed
    # logins at 401 instead of coercing them to 403); it never rejects the
    # anonymous login request thanks to AllowAny below.
    authentication_classes: list = [JWTAuthentication]
    permission_classes = [AllowAny]

    @extend_schema(
        summary="Log in and obtain JWT tokens",
        description=(
            "Authenticates a user with email and password and returns "
            "JWT access and refresh tokens. The password is never "
            "returned or logged."
        ),
        request=LoginSerializer,
        responses={
            status.HTTP_200_OK: OpenApiResponse(
                response=LoginSuccessResponse,
                description="Authentication succeeded with new tokens.",
            ),
            status.HTTP_401_UNAUTHORIZED: OpenApiResponse(
                description=(
                    "Invalid email or password, or the user account is "
                    "inactive. The response body contains a `detail` "
                    "message."
                ),
            ),
        },
        examples=[
            OpenApiExample(
                name="Login request",
                request_only=True,
                value=_LOGIN_REQUEST_EXAMPLE,
            ),
            OpenApiExample(
                name="Login response",
                response_only=True,
                value=_LOGIN_RESPONSE_EXAMPLE,
            ),
        ],
    )
    def post(self, request):
        """Handle a login request and return JWT tokens."""
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            result = UserService.login_user(
                email=serializer.validated_data["email"],
                password=serializer.validated_data["password"],
            )
        except AuthenticationError as exc:
            raise AuthenticationFailed(detail=str(exc)) from exc

        return Response(
            {
                "access": result["access"],
                "refresh": result["refresh"],
                "user": {
                    "id": result["user"].id,
                    "email": result["user"].email,
                    "first_name": result["user"].first_name,
                    "last_name": result["user"].last_name,
                },
            },
            status=status.HTTP_200_OK,
        )


_ME_RESPONSE_EXAMPLE = {
    "id": 1,
    "email": "sam@example.com",
    "first_name": "Sam",
    "last_name": "Developer",
}


class CurrentUserAPIView(APIView):
    """Return the profile of the currently authenticated user.

    The authenticated user is resolved from the bearer access token by
    the JWT authenticator; there are no URL parameters and no database
    work in this view — ``request.user`` is simply shaped into the
    read-only ``UserProfileSerializer``.
    """

    authentication_classes: list = [JWTAuthentication]
    permission_classes = [IsAuthenticated]

    @extend_schema(
        summary="Get current user profile",
        description=(
            "Returns the profile of the user identified by the bearer "
            "access token. Only public profile fields are included — "
            "the password hash and other internal fields are never "
            "exposed."
        ),
        responses={
            status.HTTP_200_OK: OpenApiResponse(
                response=UserProfileSerializer,
                description="The authenticated user's profile.",
            ),
            status.HTTP_401_UNAUTHORIZED: OpenApiResponse(
                description=(
                    "Missing, invalid or expired access token. The " "response body contains a `detail` message."
                ),
            ),
        },
        examples=[
            OpenApiExample(
                name="Current user response",
                response_only=True,
                value=_ME_RESPONSE_EXAMPLE,
            ),
        ],
    )
    def get(self, request):
        """Handle a request for the authenticated user's profile."""
        serializer = UserProfileSerializer(instance=request.user)
        return Response(serializer.data, status=status.HTTP_200_OK)


TokenRefreshResponse = inline_serializer(
    name="TokenRefreshResponse",
    fields={
        "access": serializers.CharField(read_only=True),
    },
)

_REFRESH_REQUEST_EXAMPLE = {
    "refresh": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
}

_REFRESH_RESPONSE_EXAMPLE = {
    "access": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
}


class TokenRefreshAPIView(TokenRefreshView):
    """Refresh an expiring access token with a valid refresh token."""

    @extend_schema(
        summary="Refresh access token",
        description=(
            "Exchanges a valid refresh token for a new access token. "
            "Blacklisted refresh tokens (e.g. after logout) are rejected."
        ),
        request=TokenRefreshSerializer,
        responses={
            status.HTTP_200_OK: OpenApiResponse(
                response=TokenRefreshResponse,
                description="A fresh access token.",
            ),
            status.HTTP_400_BAD_REQUEST: OpenApiResponse(
                description="The `refresh` field is missing or malformed.",
            ),
            status.HTTP_401_UNAUTHORIZED: OpenApiResponse(
                description=(
                    "The refresh token is invalid, expired or has been "
                    "blacklisted. The response body contains a `detail` "
                    "message."
                ),
            ),
        },
        examples=[
            OpenApiExample(
                name="Refresh request",
                request_only=True,
                value=_REFRESH_REQUEST_EXAMPLE,
            ),
            OpenApiExample(
                name="Refresh response",
                response_only=True,
                value=_REFRESH_RESPONSE_EXAMPLE,
            ),
        ],
    )
    def post(self, request, *args, **kwargs):
        """Handle a token refresh request."""
        return super().post(request, *args, **kwargs)


_LOGOUT_REQUEST_EXAMPLE = {
    "refresh": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
}

_LOGOUT_RESPONSE_EXAMPLE = {
    "detail": "Logged out successfully.",
}


class LogoutAPIView(APIView):
    """Blacklist the user's refresh token (server-side logout)."""

    authentication_classes: list = [JWTAuthentication]
    permission_classes = [IsAuthenticated]

    @extend_schema(
        summary="Logout",
        description=(
            "Blacklists the provided refresh token so it can no longer "
            "be used to obtain new access tokens. The access token "
            "itself expires naturally at the end of its lifetime."
        ),
        request=LogoutSerializer,
        responses={
            status.HTTP_200_OK: OpenApiResponse(
                response=inline_serializer(
                    name="LogoutResponse",
                    fields={"detail": serializers.CharField(read_only=True)},
                ),
                description="Logout succeeded.",
            ),
            status.HTTP_400_BAD_REQUEST: OpenApiResponse(
                description=(
                    "The `refresh` field is missing or the token is " "invalid, expired or already blacklisted."
                ),
            ),
            status.HTTP_401_UNAUTHORIZED: OpenApiResponse(
                description="Missing or invalid access token.",
            ),
        },
        examples=[
            OpenApiExample(
                name="Logout request",
                request_only=True,
                value=_LOGOUT_REQUEST_EXAMPLE,
            ),
            OpenApiExample(
                name="Logout response",
                response_only=True,
                value=_LOGOUT_RESPONSE_EXAMPLE,
            ),
        ],
    )
    def post(self, request):
        """Handle a logout request."""
        serializer = LogoutSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            UserService.logout_user(refresh_token=serializer.validated_data["refresh"])
        except AuthenticationError as exc:
            raise ValidationError({"detail": str(exc)}) from exc

        return Response(
            {"detail": "Logged out successfully."},
            status=status.HTTP_200_OK,
        )


_CHANGE_PASSWORD_REQUEST_EXAMPLE = {
    "old_password": "StrongPassword123!",
    "new_password": "NewStrongPassword456!",
    "confirm_password": "NewStrongPassword456!",
}

_CHANGE_PASSWORD_RESPONSE_EXAMPLE = {
    "detail": "Password changed successfully.",
}


class ChangePasswordAPIView(APIView):
    """Change the authenticated user's password."""

    authentication_classes: list = [JWTAuthentication]
    permission_classes = [IsAuthenticated]

    @extend_schema(
        summary="Change password",
        description=(
            "Verifies the current password and rotates it to a new one. "
            "The new password is checked against Django's configured "
            "password validators and is stored hashed. Existing tokens "
            "remain valid; use /auth/logout/ to revoke them."
        ),
        request=ChangePasswordSerializer,
        responses={
            status.HTTP_200_OK: OpenApiResponse(
                response=inline_serializer(
                    name="ChangePasswordResponse",
                    fields={"detail": serializers.CharField(read_only=True)},
                ),
                description="Password changed.",
            ),
            status.HTTP_400_BAD_REQUEST: OpenApiResponse(
                description=(
                    "Validation error: wrong old password, mismatched "
                    "confirmation, or a new password that fails Django's "
                    "password validators."
                ),
            ),
            status.HTTP_401_UNAUTHORIZED: OpenApiResponse(
                description="Missing or invalid access token.",
            ),
        },
        examples=[
            OpenApiExample(
                name="Change password request",
                request_only=True,
                value=_CHANGE_PASSWORD_REQUEST_EXAMPLE,
            ),
            OpenApiExample(
                name="Change password response",
                response_only=True,
                value=_CHANGE_PASSWORD_RESPONSE_EXAMPLE,
            ),
        ],
    )
    def post(self, request):
        """Handle a change-password request."""
        serializer = ChangePasswordSerializer(
            data=request.data,
            context={"user": request.user},
        )
        serializer.is_valid(raise_exception=True)

        try:
            UserService.change_password(
                user=request.user,
                old_password=serializer.validated_data["old_password"],
                new_password=serializer.validated_data["new_password"],
            )
        except AuthenticationError as exc:
            raise ValidationError({"detail": str(exc)}) from exc

        return Response(
            {"detail": "Password changed successfully."},
            status=status.HTTP_200_OK,
        )


_FORGOT_PASSWORD_REQUEST_EXAMPLE = {
    "email": "sam@example.com",
}

_FORGOT_PASSWORD_RESPONSE_EXAMPLE = {
    "detail": "If an account exists, a password reset link has been sent.",
}


class ForgotPasswordAPIView(APIView):
    """Request a password-reset email for an account."""

    # Reachable without authentication — the user may be locked out.
    authentication_classes: list = []
    permission_classes = [AllowAny]

    @extend_schema(
        summary="Forgot password",
        description=(
            "Generates a secure, time-limited reset token and queues a "
            "password reset email via Celery. The response is identical "
            "whether or not the email is registered, so the endpoint "
            "cannot be used to enumerate accounts."
        ),
        request=ForgotPasswordSerializer,
        responses={
            status.HTTP_200_OK: OpenApiResponse(
                response=inline_serializer(
                    name="ForgotPasswordResponse",
                    fields={"detail": serializers.CharField(read_only=True)},
                ),
                description="Request accepted.",
            ),
            status.HTTP_400_BAD_REQUEST: OpenApiResponse(
                description="The `email` field is missing or malformed.",
            ),
        },
        examples=[
            OpenApiExample(
                name="Forgot password request",
                request_only=True,
                value=_FORGOT_PASSWORD_REQUEST_EXAMPLE,
            ),
            OpenApiExample(
                name="Forgot password response",
                response_only=True,
                value=_FORGOT_PASSWORD_RESPONSE_EXAMPLE,
            ),
        ],
    )
    def post(self, request):
        """Handle a forgot-password request."""
        serializer = ForgotPasswordSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        reset_url = request.build_absolute_uri(reverse("users:reset-password"))
        UserService.request_password_reset(
            email=serializer.validated_data["email"],
            reset_url=reset_url,
        )

        return Response(
            {"detail": "If an account exists, a password reset link has been sent."},
            status=status.HTTP_200_OK,
        )


_RESET_PASSWORD_REQUEST_EXAMPLE = {
    "email": "sam@example.com",
    "token": "a1b2c3d4e5f6...",
    "new_password": "NewStrongPassword456!",
    "confirm_password": "NewStrongPassword456!",
}

_RESET_PASSWORD_RESPONSE_EXAMPLE = {
    "detail": "Password reset successfully.",
}


class ResetPasswordAPIView(APIView):
    """Reset a forgotten password using the emailed token."""

    # Reachable without authentication — the user is locked out.
    authentication_classes: list = []
    permission_classes = [AllowAny]

    @extend_schema(
        summary="Reset password",
        description=(
            "Validates the one-time reset token from the email and sets "
            "a new password. The token is automatically invalidated once "
            "the password changes, so it can never be replayed."
        ),
        request=ResetPasswordSerializer,
        responses={
            status.HTTP_200_OK: OpenApiResponse(
                response=inline_serializer(
                    name="ResetPasswordResponse",
                    fields={"detail": serializers.CharField(read_only=True)},
                ),
                description="Password reset.",
            ),
            status.HTTP_400_BAD_REQUEST: OpenApiResponse(
                description=(
                    "Validation error: invalid/expired token, mismatched "
                    "confirmation, or a new password that fails Django's "
                    "password validators."
                ),
            ),
        },
        examples=[
            OpenApiExample(
                name="Reset password request",
                request_only=True,
                value=_RESET_PASSWORD_REQUEST_EXAMPLE,
            ),
            OpenApiExample(
                name="Reset password response",
                response_only=True,
                value=_RESET_PASSWORD_RESPONSE_EXAMPLE,
            ),
        ],
    )
    def post(self, request):
        """Handle a reset-password request."""
        serializer = ResetPasswordSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            UserService.reset_password(
                email=serializer.validated_data["email"],
                token=serializer.validated_data["token"],
                new_password=serializer.validated_data["new_password"],
            )
        except AuthenticationError as exc:
            raise ValidationError({"detail": str(exc)}) from exc

        return Response(
            {"detail": "Password reset successfully."},
            status=status.HTTP_200_OK,
        )


_VERIFY_EMAIL_REQUEST_EXAMPLE = {
    "email": "sam@example.com",
    "token": "a1b2c3d4e5f6...",
}

_VERIFY_EMAIL_RESPONSE_EXAMPLE = {
    "detail": "Email verified successfully.",
}


class VerifyEmailAPIView(APIView):
    """Verify a user's email address with a one-time token."""

    # Reachable without authentication — the user clicks a link in email.
    authentication_classes: list = []
    permission_classes = [AllowAny]

    @extend_schema(
        summary="Verify email address",
        description=(
            "Marks the user's email as verified using the one-time token "
            "from the verification email. Tokens stop validating as soon "
            "as the email is verified, and the endpoint refuses to verify "
            "an already-verified account."
        ),
        request=VerifyEmailSerializer,
        responses={
            status.HTTP_200_OK: OpenApiResponse(
                response=inline_serializer(
                    name="VerifyEmailResponse",
                    fields={"detail": serializers.CharField(read_only=True)},
                ),
                description="Email verified.",
            ),
            status.HTTP_400_BAD_REQUEST: OpenApiResponse(
                description=("Validation error: invalid/expired token or an " "already-verified email."),
            ),
        },
        examples=[
            OpenApiExample(
                name="Verify email request",
                request_only=True,
                value=_VERIFY_EMAIL_REQUEST_EXAMPLE,
            ),
            OpenApiExample(
                name="Verify email response",
                response_only=True,
                value=_VERIFY_EMAIL_RESPONSE_EXAMPLE,
            ),
        ],
    )
    def post(self, request):
        """Handle an email-verification request."""
        serializer = VerifyEmailSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            UserService.verify_email(
                email=serializer.validated_data["email"],
                token=serializer.validated_data["token"],
            )
        except AuthenticationError as exc:
            raise ValidationError({"detail": str(exc)}) from exc

        return Response(
            {"detail": "Email verified successfully."},
            status=status.HTTP_200_OK,
        )


_RESEND_VERIFICATION_RESPONSE_EXAMPLE = {
    "detail": "Verification email sent.",
}


class ResendVerificationAPIView(APIView):
    """Resend the verification email to the authenticated user."""

    authentication_classes: list = [JWTAuthentication]
    permission_classes = [IsAuthenticated]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "resend_verification"

    @extend_schema(
        summary="Resend verification email",
        description=(
            "Issues a fresh verification token and emails it to the "
            "authenticated user. Only available to unverified accounts "
            "and throttled to prevent abuse."
        ),
        responses={
            status.HTTP_200_OK: OpenApiResponse(
                response=inline_serializer(
                    name="ResendVerificationResponse",
                    fields={"detail": serializers.CharField(read_only=True)},
                ),
                description="Verification email queued.",
            ),
            status.HTTP_400_BAD_REQUEST: OpenApiResponse(
                description="The email is already verified.",
            ),
            status.HTTP_401_UNAUTHORIZED: OpenApiResponse(
                description="Missing or invalid access token.",
            ),
            status.HTTP_429_TOO_MANY_REQUESTS: OpenApiResponse(
                description="Too many resend requests — try again later.",
            ),
        },
        examples=[
            OpenApiExample(
                name="Resend verification response",
                response_only=True,
                value=_RESEND_VERIFICATION_RESPONSE_EXAMPLE,
            ),
        ],
    )
    def post(self, request):
        """Handle a resend-verification request."""
        verify_url = request.build_absolute_uri(reverse("users:verify-email"))
        try:
            UserService.resend_verification_email(
                user=request.user,
                verify_url=verify_url,
            )
        except AuthenticationError as exc:
            raise ValidationError({"detail": str(exc)}) from exc

        return Response(
            {"detail": "Verification email sent."},
            status=status.HTTP_200_OK,
        )

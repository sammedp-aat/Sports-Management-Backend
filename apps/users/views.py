# ============================================================
#  HTTP interface (views) for users.
#
#  Views are intentionally thin: they parse the request, delegate
#  to services/selectors, and shape the response. Business logic
#  lives in services.py and query logic in selectors.py.
# ============================================================

from drf_spectacular.utils import (
    OpenApiExample,
    OpenApiResponse,
    extend_schema,
    inline_serializer,
)
from rest_framework import serializers, status
from rest_framework.exceptions import AuthenticationFailed
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.authentication import JWTAuthentication

from apps.users.serializers import LoginSerializer, RegistrationSerializer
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

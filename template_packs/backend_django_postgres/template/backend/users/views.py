from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from users.authentication import AuthenticatedRequest
from users.serializers import AccessTokenSerializer, LoginSerializer, RegisterSerializer, UserSerializer
from users.services import authenticate_user, register_user
from users.tokens import create_access_token


class RegisterView(APIView):
    """Rejestracja użytkownika."""

    authentication_classes = ()
    permission_classes = (AllowAny,)

    def post(self, request: Request) -> Response:
        """Tworzy konto i zwraca jego dane."""
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = register_user(**serializer.validated_data)
        return Response(UserSerializer(user).data, status=status.HTTP_201_CREATED)


class LoginView(APIView):
    """Logowanie użytkownika."""

    authentication_classes = ()
    permission_classes = (AllowAny,)

    def post(self, request: Request) -> Response:
        """Sprawdza email i hasło i zwraca token dostępu."""
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = authenticate_user(**serializer.validated_data)
        return Response(AccessTokenSerializer({"access_token": create_access_token(user)}).data)


class CurrentUserView(APIView):
    """Dane zalogowanego użytkownika."""

    def get(self, request: AuthenticatedRequest) -> Response:
        """Zwraca użytkownika, na którego wskazuje token."""
        return Response(UserSerializer(request.user).data)

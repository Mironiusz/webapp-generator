from typing import override

from rest_framework.authentication import BaseAuthentication
from rest_framework.exceptions import AuthenticationFailed
from rest_framework.request import Request

from users.models import User
from users.services import ensure_user_is_active
from users.tokens import read_user_id


class AuthenticatedRequest(Request):
    """Typ requestu w chronionym widoku, w którym użytkownik jest zawsze zalogowany."""

    user: User


class AccessTokenAuthentication(BaseAuthentication):
    """Rozpoznaje użytkownika po tokenie z nagłówka Authorization."""

    @override
    def authenticate(self, request: Request) -> tuple[User, None] | None:
        """
        Zwraca użytkownika z tokena albo None, gdy request nie ma tokena Bearer.
        Czyta go z bazy przy każdym żądaniu, więc wyłączone konto traci dostęp od razu.
        """
        scheme, _, token = request.headers.get("Authorization", "").partition(" ")
        if scheme.lower() != "bearer":
            return None

        user = User.objects.filter(pk=read_user_id(token)).first()
        if user is None:
            raise AuthenticationFailed
        ensure_user_is_active(user)
        return user, None

    @override
    def authenticate_header(self, request: Request) -> str:
        """Podaje schemat uwierzytelniania. Bez niego DRF zamienia 401 na 403."""
        return "Bearer"

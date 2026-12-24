import logging
from datetime import UTC, datetime

import jwt
from django.conf import settings
from rest_framework.exceptions import AuthenticationFailed

from users.models import User

logger = logging.getLogger(__name__)


def create_access_token(user: User) -> str:
    """Tworzy podpisany token JWT, który wskazuje użytkownika i wygasa po JWT_LIFETIME."""
    issued_at = datetime.now(UTC)
    claims = {"sub": str(user.pk), "iat": issued_at, "exp": issued_at + settings.JWT_LIFETIME}
    return jwt.encode(claims, settings.SECRET_KEY, algorithm=settings.JWT_ALGORITHM)


def read_user_id(token: str) -> int:
    """Zwraca id użytkownika z tokena. Dla niepoprawnego albo wygasłego tokena rzuca AuthenticationFailed."""
    try:
        claims = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.JWT_ALGORITHM], options={"require": ["sub", "iat", "exp"]})
        return int(claims["sub"])
    except (jwt.InvalidTokenError, ValueError) as error:
        logger.info("Odrzucono token: %s", type(error).__name__)
        raise AuthenticationFailed from error

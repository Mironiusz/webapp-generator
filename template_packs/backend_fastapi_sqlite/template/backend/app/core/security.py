from __future__ import annotations

from datetime import UTC, datetime, timedelta

import jwt
from pwdlib import PasswordHash

from app.core.config import get_settings
from app.core.logger import get_logger

logger = get_logger(__name__)
password_hash = PasswordHash.recommended()
settings = get_settings()

_DUMMY_PASSWORD_HASH = password_hash.hash("dummy-password")


class TokenValidationError(Exception):
    """Wyjątek rzucany, gdy tokenu JWT nie da się zweryfikować."""


def hash_password(plain: str) -> str:
    """Hashuje hasło algorytmem Argon2."""
    return password_hash.hash(plain)


def verify_password(plain: str, hashed: str) -> bool:
    """Sprawdza, czy hasło pasuje do zapisanego hasha."""
    return password_hash.verify(plain, hashed)


def verify_dummy_password(plain: str) -> None:
    """Weryfikuje hasło na atrapie hasha, żeby logowanie na nieistniejący email trwało tyle samo co logowanie złym hasłem."""
    password_hash.verify(plain, _DUMMY_PASSWORD_HASH)


def create_access_token(subject: str) -> str:
    """Tworzy podpisany token dostępowy JWT dla podanego `sub`.

    Token jest ważny przez `auth.token_lifetime_min` minut od chwili wydania.
    """
    issued_at = datetime.now(UTC)
    expires_at = issued_at + timedelta(minutes=settings.auth.token_lifetime_min)
    payload = {"sub": subject, "iat": issued_at, "exp": expires_at}

    return jwt.encode(
        payload,
        settings.auth.secret_key.get_secret_value(),
        algorithm=settings.auth.algorithm,
    )


def decode_access_token(token: str) -> str:
    """Weryfikuje token JWT i zwraca jego `sub`.

    Rzuca TokenValidationError, gdy token ma zły podpis, wygasł albo nie ma `exp`, `iat` lub `sub`.
    """
    try:
        payload = jwt.decode(
            jwt=token,
            key=settings.auth.secret_key.get_secret_value(),
            algorithms=[settings.auth.algorithm],
            options={"require": ["exp", "iat", "sub"]},
        )
    except jwt.InvalidTokenError as exc:
        logger.info("Odrzucono niepoprawny token JWT: %s", type(exc).__name__)
        raise TokenValidationError from exc

    sub: str = payload["sub"]
    return sub

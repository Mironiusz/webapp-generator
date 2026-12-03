from datetime import UTC, datetime, timedelta
from typing import Any

import jwt
import pytest

from app.core.config import get_settings
from app.core.security import TokenValidationError, create_access_token, decode_access_token, hash_password, verify_dummy_password, verify_password

PASSWORD = "Haslo-testowe-123"


def _secret_key() -> str:
    """Zwraca klucz podpisu tokenów z ustawień testów."""
    return get_settings().auth.secret_key.get_secret_value()


def _claims(sub: str = "42", lifetime: timedelta = timedelta(minutes=5)) -> dict[str, Any]:
    """Buduje komplet claimów tokena z podanym czasem życia liczonym od teraz."""
    issued_at = datetime.now(UTC)
    return {"sub": sub, "iat": issued_at, "exp": issued_at + lifetime}


def test_hash_password_stores_verifiable_hash_instead_of_password() -> None:
    """Sprawdza, że hash Argon2 różni się od hasła, pasuje do niego i nie pasuje do innego hasła."""
    hashed = hash_password(PASSWORD)
    assert hashed != PASSWORD
    assert hashed.startswith("$argon2")
    assert verify_password(PASSWORD, hashed)
    assert not verify_password("Inne-haslo-123", hashed)


def test_hash_password_uses_random_salt() -> None:
    """Sprawdza, że to samo hasło daje za każdym razem inny hash."""
    assert hash_password(PASSWORD) != hash_password(PASSWORD)


def test_verify_dummy_password_runs_real_argon2_verification(verified_password_hashes: list[str]) -> None:
    """Sprawdza, że atrapa naprawdę liczy weryfikację Argon2, więc trwa tyle co sprawdzenie prawdziwego hasła."""
    verify_dummy_password(PASSWORD)
    assert len(verified_password_hashes) == 1
    assert verified_password_hashes[0].startswith("$argon2")


def test_access_token_round_trip_returns_subject() -> None:
    """Sprawdza, że token wydany dla `sub` po weryfikacji zwraca ten sam `sub`."""
    assert decode_access_token(create_access_token("42")) == "42"


def test_access_token_lives_for_configured_lifetime() -> None:
    """Sprawdza, że różnica między exp a iat to AUTH__TOKEN_LIFETIME_MIN minut."""
    claims = jwt.decode(create_access_token("42"), options={"verify_signature": False})
    assert claims["exp"] - claims["iat"] == get_settings().auth.token_lifetime_min * 60


@pytest.mark.parametrize("missing_claim", ["sub", "iat", "exp"])
def test_decode_rejects_token_without_required_claim(missing_claim: str) -> None:
    """Sprawdza, że token bez `sub`, `iat` albo `exp` jest odrzucany."""
    claims = _claims()
    del claims[missing_claim]
    with pytest.raises(TokenValidationError):
        decode_access_token(jwt.encode(claims, _secret_key(), algorithm="HS256"))


def test_decode_rejects_expired_token() -> None:
    """Sprawdza, że token po czasie `exp` jest odrzucany."""
    token = jwt.encode(_claims(lifetime=timedelta(seconds=-1)), _secret_key(), algorithm="HS256")
    with pytest.raises(TokenValidationError):
        decode_access_token(token)


def test_decode_rejects_token_signed_with_other_key() -> None:
    """Sprawdza, że token podpisany innym kluczem jest odrzucany."""
    token = jwt.encode(_claims(), "inny-klucz-" + "x" * 64, algorithm="HS256")
    with pytest.raises(TokenValidationError):
        decode_access_token(token)


def test_decode_rejects_token_signed_with_other_algorithm() -> None:
    """Sprawdza, że token podpisany poprawnym kluczem, ale innym algorytmem niż AUTH__ALGORITHM, jest odrzucany."""
    token = jwt.encode(_claims(), _secret_key(), algorithm="HS512")
    with pytest.raises(TokenValidationError):
        decode_access_token(token)


def test_decode_rejects_malformed_token() -> None:
    """Sprawdza, że napis, który nie jest tokenem JWT, jest odrzucany."""
    with pytest.raises(TokenValidationError):
        decode_access_token("to-nie-jest-token")

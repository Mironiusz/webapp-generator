from datetime import UTC, datetime, timedelta

import jwt
import pytest
from django.conf import settings
from rest_framework.exceptions import AuthenticationFailed

from users.models import User
from users.tokens import create_access_token, read_user_id

OTHER_KEY = "other-secret-key-for-pytest-only-0123456789"


def _encode(key: str = settings.SECRET_KEY, algorithm: str = "HS256", lifetime: timedelta = timedelta(minutes=5), **claims: object) -> str:
    """Podpisuje poprawny token użytkownika 42, w którym test zmienia jedną rzecz. Pole o wartości None znika."""
    issued_at = datetime.now(UTC)
    all_claims = {"sub": "42", "iat": issued_at, "exp": issued_at + lifetime, **claims}
    return jwt.encode({name: value for name, value in all_claims.items() if value is not None}, key, algorithm=algorithm)


def test_token_has_only_user_id_and_times() -> None:
    """Token zawiera tylko id użytkownika i czasy, a żyje tyle, ile mówi ACCESS_TOKEN_LIFETIME_MINUTES."""
    claims = jwt.decode(create_access_token(User(pk=42)), options={"verify_signature": False})
    assert claims.keys() == {"sub", "iat", "exp"}
    assert claims["sub"] == "42"
    assert claims["exp"] - claims["iat"] == 45 * 60


def test_reads_user_id_from_created_token() -> None:
    """KA-API-05: z wydanego tokena da się odczytać id użytkownika."""
    assert read_user_id(create_access_token(User(pk=42))) == 42


def test_accepts_token_built_by_test() -> None:
    """Token z _encode bez zmian jest poprawny, więc pozostałe testy odrzucają go z właściwego powodu."""
    assert read_user_id(_encode()) == 42


@pytest.mark.parametrize(
    "token",
    [
        pytest.param("to-nie-jest-token", id="not_a_token"),
        pytest.param("", id="empty"),
        pytest.param(_encode(lifetime=timedelta(seconds=-1)), id="expired"),
        pytest.param(_encode(key=OTHER_KEY), id="other_key"),
        pytest.param(_encode(key=settings.SECRET_KEY * 2, algorithm="HS512"), id="other_key_and_algorithm"),
        pytest.param(_encode(sub=None), id="without_sub"),
        pytest.param(_encode(iat=None), id="without_iat"),
        pytest.param(_encode(exp=None), id="without_exp"),
        pytest.param(_encode(sub="nie-liczba"), id="sub_is_not_id"),
    ],
)
def test_rejects_invalid_token(token: str) -> None:
    """KA-API-04: token niepoprawny, wygasły, podpisany inaczej albo bez wymaganego pola jest odrzucany."""
    with pytest.raises(AuthenticationFailed):
        read_user_id(token)


@pytest.mark.filterwarnings("ignore::jwt.warnings.InsecureKeyLengthWarning")
def test_rejects_token_signed_with_other_algorithm() -> None:
    """Algorytm wybiera backend, więc token podpisany dobrym kluczem, ale innym algorytmem, jest odrzucany."""
    with pytest.raises(AuthenticationFailed):
        read_user_id(_encode(algorithm="HS512"))

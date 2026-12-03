import pytest
from pydantic import ValidationError

from app.modules.users.models import User
from app.modules.users.schemas import UserCreate, UserLogin, UserRead

EMAIL = "jan@example.com"
PASSWORD = "Haslo-testowe-123"
TOO_LONG_EMAIL = "a" * 64 + "@" + ".".join(["b" * 63] * 3) + ".com"


@pytest.mark.parametrize("schema", [UserCreate, UserLogin])
def test_email_is_lowercased(schema: type[UserCreate | UserLogin]) -> None:
    """Sprawdza, że email jest sprowadzany do małych liter także w części przed @."""
    assert schema(email="Jan.Kowalski@Example.COM", password=PASSWORD).email == "jan.kowalski@example.com"


@pytest.mark.parametrize("schema", [UserCreate, UserLogin])
@pytest.mark.parametrize("email", ["bez-malpy", "jan@", "@example.com", TOO_LONG_EMAIL])
def test_invalid_email_is_rejected(schema: type[UserCreate | UserLogin], email: str) -> None:
    """Sprawdza, że niepoprawny email albo dłuższy niż 254 znaki jest odrzucany."""
    with pytest.raises(ValidationError):
        schema(email=email, password=PASSWORD)


@pytest.mark.parametrize("schema", [UserCreate, UserLogin])
@pytest.mark.parametrize("password_length", [8, 128])
def test_password_with_allowed_length_is_accepted(schema: type[UserCreate | UserLogin], password_length: int) -> None:
    """Sprawdza, że hasło od 8 do 128 znaków jest przyjmowane."""
    assert len(schema(email=EMAIL, password="x" * password_length).password) == password_length


@pytest.mark.parametrize("schema", [UserCreate, UserLogin])
@pytest.mark.parametrize("password_length", [7, 129])
def test_password_with_disallowed_length_is_rejected(schema: type[UserCreate | UserLogin], password_length: int) -> None:
    """Sprawdza, że hasło krótsze niż 8 albo dłuższe niż 128 znaków jest odrzucane."""
    with pytest.raises(ValidationError):
        schema(email=EMAIL, password="x" * password_length)


@pytest.mark.parametrize("username_length", [3, 64])
def test_username_with_allowed_length_is_accepted(username_length: int) -> None:
    """Sprawdza, że username od 3 do 64 znaków jest przyjmowany."""
    assert UserCreate(email=EMAIL, password=PASSWORD, username="u" * username_length).username == "u" * username_length


@pytest.mark.parametrize("username_length", [2, 65])
def test_username_with_disallowed_length_is_rejected(username_length: int) -> None:
    """Sprawdza, że username krótszy niż 3 albo dłuższy niż 64 znaki jest odrzucany."""
    with pytest.raises(ValidationError):
        UserCreate(email=EMAIL, password=PASSWORD, username="u" * username_length)


def test_username_is_optional() -> None:
    """Sprawdza, że rejestracja bez username daje username równe None."""
    assert UserCreate(email=EMAIL, password=PASSWORD).username is None


def test_fields_outside_contract_are_ignored() -> None:
    """Sprawdza, że pola spoza kontraktu, np. is_active, nie trafiają do danych rejestracji."""
    payload = UserCreate.model_validate({"email": EMAIL, "password": PASSWORD, "is_active": False, "id": 99})
    assert payload.model_dump() == {"username": None, "email": EMAIL, "password": PASSWORD}


def test_user_read_never_exposes_password_hash() -> None:
    """Sprawdza, że obiekt użytkownika zwracany przez API ma kształt z kontraktu i nie zawiera hasha hasła."""
    user = User(id=1, username=None, email=EMAIL, pass_hash="$argon2id$hash", is_active=True)
    assert UserRead.model_validate(user).model_dump() == {"id": 1, "username": None, "email": EMAIL, "is_active": True}

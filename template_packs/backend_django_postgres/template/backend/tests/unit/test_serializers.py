import pytest

from tests.conftest import EMAIL, EMAIL_WITH_254_CHARACTERS, PASSWORD, USERNAME
from users.models import User
from users.serializers import LoginSerializer, RegisterSerializer, UserSerializer

EMAIL_WITH_255_CHARACTERS = "a" * 64 + "@" + ".".join(["b" * 63, "c" * 63, "d" * 58]) + ".com"
EMAIL_LONGER_IN_LOWERCASE = "\u0130" + EMAIL_WITH_254_CHARACTERS[1:]

both_serializers = pytest.mark.parametrize("serializer_class", [LoginSerializer, RegisterSerializer])


def _invalid_fields(serializer_class: type[LoginSerializer], **data: object) -> set[str]:
    """Zwraca nazwy pól, które nie przeszły walidacji, dla poprawnych danych z podanymi zmianami."""
    serializer = serializer_class(data={"email": EMAIL, "password": PASSWORD, **data})
    serializer.is_valid()
    return set(serializer.errors)


@both_serializers
@pytest.mark.parametrize("email", [EMAIL, "Janina.Testowa@Example.COM", EMAIL_WITH_254_CHARACTERS])
def test_accepts_valid_email(serializer_class: type[LoginSerializer], email: str) -> None:
    """Spec 10.1: przechodzi poprawny adres do 254 znaków, niezależnie od wielkości liter."""
    assert _invalid_fields(serializer_class, email=email) == set()


@both_serializers
@pytest.mark.parametrize("email", ["", "bez-malpy", "jan@", "@example.com", f" {EMAIL}", f"{EMAIL} ", EMAIL_WITH_255_CHARACTERS, EMAIL_LONGER_IN_LOWERCASE, 12345678, None])
def test_rejects_invalid_email(serializer_class: type[LoginSerializer], email: object) -> None:
    """KA-API-03 i KA-API-08: adres niepoprawny, za długi, ze spacją na brzegu albo innego typu jest odrzucany."""
    assert _invalid_fields(serializer_class, email=email) == {"email"}


@both_serializers
@pytest.mark.parametrize("password", ["x" * 8, "x" * 128, "password", "12345678", " " * 8])
def test_accepts_any_password_of_allowed_length(serializer_class: type[LoginSerializer], password: str) -> None:
    """Spec 10.1: hasło ma tylko regułę długości, więc przechodzi też przykład ze specyfikacji."""
    assert _invalid_fields(serializer_class, password=password) == set()


@both_serializers
@pytest.mark.parametrize("password", ["", "x" * 7, "x" * 129, "\U0001f600" * 4, 12345678, True, ["x" * 8], None])
def test_rejects_invalid_password(serializer_class: type[LoginSerializer], password: object) -> None:
    """KA-API-03 i KA-API-08: hasło o złej długości albo innego typu niż tekst jest odrzucane."""
    assert _invalid_fields(serializer_class, password=password) == {"password"}


@pytest.mark.parametrize("username", ["u" * 3, "u" * 64, "   ", None])
def test_accepts_username_of_allowed_length(username: str | None) -> None:
    """Spec 10.1: przechodzi nazwa od 3 do 64 znaków albo null."""
    assert _invalid_fields(RegisterSerializer, username=username) == set()


@pytest.mark.parametrize("username", ["", "u" * 2, "u" * 65, "jan\x00ina", 12345678])
def test_rejects_invalid_username(username: object) -> None:
    """KA-API-08: nazwa o złej długości, ze znakiem NUL albo innego typu niż tekst jest odrzucana."""
    assert _invalid_fields(RegisterSerializer, username=username) == {"username"}


@both_serializers
def test_requires_email_and_password(serializer_class: type[LoginSerializer]) -> None:
    """KA-API-03 i KA-API-08: brak wymaganego pola jest błędem."""
    serializer = serializer_class(data={})
    assert not serializer.is_valid()
    assert set(serializer.errors) == {"email", "password"}


def test_registration_data_has_only_contract_fields() -> None:
    """Spec 10.1: pola spoza kontraktu znikają, a pominięty username ma wartość None."""
    serializer = RegisterSerializer(data={"email": EMAIL, "password": PASSWORD, "is_active": False, "id": 99})
    assert serializer.is_valid()
    assert serializer.validated_data == {"email": EMAIL, "password": PASSWORD, "username": None}


def test_keeps_spaces_around_password_and_username() -> None:
    """Spacje na brzegach hasła i nazwy użytkownika są ich częścią, więc nie znikają."""
    serializer = RegisterSerializer(data={"email": EMAIL, "password": f" {PASSWORD} ", "username": f" {USERNAME} "})
    assert serializer.is_valid()
    assert serializer.validated_data == {"email": EMAIL, "password": f" {PASSWORD} ", "username": f" {USERNAME} "}


def test_user_response_has_only_contract_fields() -> None:
    """Spec 10.1: odpowiedź z użytkownikiem nie ma hasha hasła ani dat."""
    user = User(pk=1, email=EMAIL, username=None, password="hash")
    assert UserSerializer(user).data == {"id": 1, "username": None, "email": EMAIL, "is_active": True}

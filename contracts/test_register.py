import pytest

from contracts.helpers import REGISTER_PATH, assert_error, create_field_value


def test_register_returns_created_user(client, credentials, username):
    """Sprawdza, czy poprawna rejestracja zwraca 201 i obiekt użytkownika tylko z polami z kontraktu, z liczbowym id i is_active o wartości true (KA-API-07, spec 10.1)."""
    response = client.post(REGISTER_PATH, json={**credentials, "username": username})
    assert response.status_code == 201
    assert response.json().keys() == {"id", "username", "email", "is_active"}
    assert type(response.json()["id"]) is int
    assert response.json()["is_active"] is True


def test_register_without_username_returns_null_username(client, credentials):
    """Sprawdza, czy rejestracja bez username zwraca 201, a username w odpowiedzi ma wartość null (KA-API-07)."""
    response = client.post(REGISTER_PATH, json=credentials)
    assert response.status_code == 201
    assert response.json()["username"] is None


def test_register_ignores_fields_outside_contract(client, credentials):
    """Sprawdza, czy is_active o wartości false wysłane przy rejestracji nie wpływa na wynik, więc użytkownik jest aktywny (KA-API-07, spec 10.1)."""
    response = client.post(REGISTER_PATH, json={**credentials, "is_active": False})
    assert response.status_code == 201
    assert response.json()["is_active"] is True


def test_register_returns_email_in_lowercase(client, credentials):
    """Sprawdza, czy email wysłany wielkimi literami wraca zapisany małymi (spec 10.1)."""
    response = client.post(REGISTER_PATH, json={**credentials, "email": credentials["email"].upper()})
    assert response.status_code == 201
    assert response.json()["email"] == credentials["email"]


@pytest.mark.parametrize("field", ["email", "password"])
def test_register_rejects_missing_field(client, credentials, field):
    """Sprawdza, czy brak wymaganego pola daje 400 Invalid request data (KA-API-08)."""
    credentials.pop(field)
    response = client.post(REGISTER_PATH, json=credentials)
    assert_error(response, 400, "Invalid request data")


def test_register_rejects_invalid_email(client, credentials):
    """Sprawdza, czy niepoprawny adres email daje 400 Invalid request data (KA-API-08)."""
    credentials["email"] = "asdasda@"
    response = client.post(REGISTER_PATH, json=credentials)
    assert_error(response, 400, "Invalid request data")


@pytest.mark.parametrize(
    ("field", "length"),
    [
        pytest.param("password", 8, id="shortest_password"),
        pytest.param("password", 128, id="longest_password"),
        pytest.param("username", 3, id="shortest_username"),
        pytest.param("username", 64, id="longest_username"),
        pytest.param("email", 254, id="longest_email"),
    ],
)
def test_register_accepts_field_with_boundary_length(client, credentials, field, length):
    """Sprawdza, czy pole o najmniejszej albo największej dozwolonej długości przechodzi walidację i rejestracja zwraca 201 (spec 10.1)."""
    credentials[field] = create_field_value(length, field)
    response = client.post(REGISTER_PATH, json=credentials)
    assert response.status_code == 201


@pytest.mark.parametrize(
    ("field", "length"),
    [
        pytest.param("password", 7, id="too_short_password"),
        pytest.param("password", 129, id="too_long_password"),
        pytest.param("username", 2, id="too_short_username"),
        pytest.param("username", 65, id="too_long_username"),
        pytest.param("email", 255, id="too_long_email"),
    ],
)
def test_register_rejects_field_with_disallowed_length(client, credentials, field, length):
    """Sprawdza, czy pole o jeden znak za krótkie albo za długie daje 400 Invalid request data (KA-API-08, spec 10.1)."""
    credentials[field] = create_field_value(length, field)
    response = client.post(REGISTER_PATH, json=credentials)
    assert_error(response, 400, "Invalid request data")


@pytest.mark.parametrize(
    ("field", "value"),
    [
        pytest.param("email", 12345678, id="number_as_email"),
        pytest.param("password", 12345678, id="number_as_password"),
        pytest.param("username", 12345678, id="number_as_username"),
    ],
)
def test_register_rejects_wrong_field_type(client, credentials, field, value):
    """
    Sprawdza, czy liczba zamiast tekstu daje 400 Invalid request data (spec 10.1).
    Liczba ma 8 cyfr, więc po zamianie na tekst hasło i username przeszłyby walidację długości.
    """
    credentials[field] = value
    response = client.post(REGISTER_PATH, json=credentials)
    assert_error(response, 400, "Invalid request data")


@pytest.mark.usefixtures("registered_user")
@pytest.mark.parametrize("in_uppercase", [pytest.param(False, id="same_email"), pytest.param(True, id="email_in_uppercase")])
def test_register_rejects_existing_email(client, credentials, in_uppercase):
    """
    Sprawdza, czy email istniejącego użytkownika daje 409 User already exists, także zapisany innymi literami (KA-API-09).
    Request nie ma username, żeby kolidował tylko email.
    """
    if in_uppercase:
        credentials["email"] = credentials["email"].upper()
    response = client.post(REGISTER_PATH, json=credentials)
    assert_error(response, 409, "User already exists")


def test_register_rejects_existing_username(client, credentials, registered_user):
    """
    Sprawdza, czy username istniejącego użytkownika daje 409 User already exists (KA-API-09).
    Request ma nowy email, żeby kolidował tylko username.
    """
    credentials["email"] = create_field_value(64, "email")
    response = client.post(REGISTER_PATH, json={**credentials, "username": registered_user["username"]})
    assert_error(response, 409, "User already exists")


def test_register_rejects_malformed_json(client):
    """Sprawdza, czy ucięty JSON w body daje 400 Invalid request data, a nie domyślny błąd frameworka (spec 10.1)."""
    response = client.post(REGISTER_PATH, content='{"email": "jan@example.com", "password": ', headers={"Content-Type": "application/json"})
    assert_error(response, 400, "Invalid request data")

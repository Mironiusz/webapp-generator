import pytest

from contracts.helpers import LOGIN_PATH, assert_error, create_field_value


@pytest.mark.usefixtures("registered_user")
def test_login_returns_bearer_token(client, credentials):
    """Sprawdza, czy poprawne dane logowania dają 200 i body tylko z niepustym access_token i token_type o wartości bearer (KA-API-02, KA-DATA-03)."""
    response = client.post(LOGIN_PATH, json=credentials)
    assert response.status_code == 200
    body = response.json()
    assert body.keys() == {"access_token", "token_type"}
    assert body["access_token"]
    assert body["token_type"] == "bearer"


@pytest.mark.usefixtures("registered_user")
def test_login_accepts_email_in_uppercase(client, credentials):
    """Sprawdza, czy użytkownik zaloguje się emailem zapisanym innymi literami niż przy rejestracji (spec 10.1)."""
    credentials["email"] = credentials["email"].upper()
    response = client.post(LOGIN_PATH, json=credentials)
    assert response.status_code == 200


def test_login_rejects_unknown_email(client, credentials):
    """Sprawdza, czy email, którego nikt nie zarejestrował, daje 401 Invalid credentials (KA-API-03)."""
    response = client.post(LOGIN_PATH, json=credentials)
    assert_error(response, 401, "Invalid credentials")


@pytest.mark.usefixtures("registered_user")
def test_login_rejects_wrong_password(client, credentials):
    """
    Sprawdza, czy złe hasło istniejącego użytkownika daje 401 Invalid credentials (KA-API-03).
    Złe hasło ma dozwoloną długość, bo inaczej odrzuciłaby je walidacja.
    """
    credentials["password"] = credentials["password"].upper()
    response = client.post(LOGIN_PATH, json=credentials)
    assert_error(response, 401, "Invalid credentials")


@pytest.mark.parametrize("field", ["email", "password"])
def test_login_rejects_missing_field(client, credentials, field):
    """Sprawdza, czy brak wymaganego pola daje 400 Invalid request data (KA-API-03)."""
    credentials.pop(field)
    response = client.post(LOGIN_PATH, json=credentials)
    assert_error(response, 400, "Invalid request data")


def test_login_rejects_invalid_email(client, credentials):
    """Sprawdza, czy niepoprawny adres email daje 400 Invalid request data (KA-API-03)."""
    credentials["email"] = "asdasdasd@"
    response = client.post(LOGIN_PATH, json=credentials)
    assert_error(response, 400, "Invalid request data")


def test_login_rejects_too_short_password(client, credentials):
    """Sprawdza, czy hasło krótsze niż 8 znaków daje 400 Invalid request data, a nie 401, bo reguły walidacji są wspólne dla wszystkich endpointów (spec 10.1)."""
    credentials["password"] = create_field_value(7)
    response = client.post(LOGIN_PATH, json=credentials)
    assert_error(response, 400, "Invalid request data")

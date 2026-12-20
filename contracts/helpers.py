import secrets

import httpx2

REGISTER_PATH = "/api/v1/auth/register"
LOGIN_PATH = "/api/v1/auth/login"
ME_PATH = "/api/v1/auth/me"

EMAIL_DOMAIN = "example.com"
EMAIL_LOCAL_PART_MAX_LENGTH = 64


def _create_random_text(length: int) -> str:
    """
    Zwraca losowy tekst z cyfr i małych liter a-f o dokładnie podanej długości.
    Losuje z zapasem i ucina, bo token_hex daje zawsze parzystą liczbę znaków.
    """
    return secrets.token_hex(length)[:length]


def create_field_value(length: int, field: str | None = None) -> str:
    """
    Zwraca losową wartość pola email, password albo username o podanej długości, która łamie co najwyżej regułę długości.
    Długi email ma wydłużoną domenę, bo część przed @ ma najwyżej 64 znaki i dłuższa byłaby niepoprawna niezależnie od długości całego adresu.
    """
    if field != "email":
        return _create_random_text(length)

    domain = EMAIL_DOMAIN
    while length - len(f"@{domain}") > EMAIL_LOCAL_PART_MAX_LENGTH:
        domain = f"a.{domain}"

    return f"{_create_random_text(length - len(f'@{domain}'))}@{domain}"


def assert_error(response: httpx2.Response, status_code: int, detail: str) -> None:
    """
    Sprawdza, czy odpowiedź ma podany status, typ application/json i body tylko z polem detail o podanej wartości (KA-API-14, spec 10.1).
    Przy statusie 401 sprawdza też nagłówek WWW-Authenticate: Bearer.
    Typ porównuje bez parametrów, bo serwer może dopisać do niego kodowanie, np. charset=utf-8.
    """
    assert response.status_code == status_code
    assert response.headers["Content-Type"].split(";")[0] == "application/json"
    assert response.json() == {"detail": detail}
    if status_code == 401:
        assert response.headers["WWW-Authenticate"] == "Bearer"

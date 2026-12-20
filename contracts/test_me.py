import pytest

from contracts.helpers import ME_PATH, assert_error


def test_me_returns_current_user(client, registered_user, access_token):
    """Sprawdza, czy poprawny token daje 200 i ten sam obiekt użytkownika, który zwróciła rejestracja (KA-API-05)."""
    response = client.get(ME_PATH, headers={"Authorization": f"Bearer {access_token}"})
    assert response.status_code == 200
    assert response.json() == registered_user


@pytest.mark.parametrize(
    "headers",
    [
        pytest.param({}, id="missing_header"),
        pytest.param({"Authorization": "Bearer not-a-token"}, id="malformed_token"),
        pytest.param({"Authorization": "Basic amFuOmhhc2xv"}, id="other_scheme"),
    ],
)
def test_me_rejects_request_without_valid_token(client, headers):
    """Sprawdza, czy brak nagłówka, tekst, który nie jest tokenem, i inny schemat niż Bearer dają 401 Not authenticated (KA-API-04)."""
    response = client.get(ME_PATH, headers=headers)
    assert_error(response, 401, "Not authenticated")


def test_me_rejects_token_with_changed_signature(client, access_token):
    """
    Sprawdza, czy token ze zmienionym podpisem daje 401 Not authenticated, czyli czy backend w ogóle sprawdza podpis (KA-API-04).
    Zmienia pierwszy znak podpisu, bo część bitów ostatniego jest ignorowana przy dekodowaniu i podpis mógłby zostać poprawny.
    """
    header, payload, signature = access_token.split(".")
    changed_character = "B" if signature[0] == "A" else "A"
    changed_token = f"{header}.{payload}.{changed_character}{signature[1:]}"
    response = client.get(ME_PATH, headers={"Authorization": f"Bearer {changed_token}"})
    assert_error(response, 401, "Not authenticated")

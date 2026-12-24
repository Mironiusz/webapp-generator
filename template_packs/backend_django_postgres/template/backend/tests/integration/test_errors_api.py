import pytest
from rest_framework.test import APIClient

from tests.assertions import assert_error
from tests.conftest import CREDENTIALS, LOGIN_PATH, ME_PATH, REGISTER_PATH
from users.models import User

FRONTEND_ORIGIN = "http://localhost:3000"
FOREIGN_ORIGIN = "http://obcy.example.com"
PREFLIGHT_HEADERS = {"Access-Control-Request-Method": "GET", "Access-Control-Request-Headers": "authorization,content-type"}


@pytest.mark.parametrize("path", ["/", "/nie-ma", "/api/v1/nie-ma", "/api/v1/auth/login/"])
def test_unknown_path_returns_not_found(api_client: APIClient, path: str) -> None:
    """Spec 10.1: nieznana ścieżka daje 404 w formacie z kontraktu, a nie stronę HTML."""
    assert_error(api_client.get(path), 404, "Not Found")


@pytest.mark.parametrize(
    ("method", "path"),
    [("GET", REGISTER_PATH), ("PUT", LOGIN_PATH), ("POST", "/health"), ("POST", ME_PATH), ("OPTIONS", ME_PATH)],
)
def test_wrong_method_without_token_returns_method_not_allowed(api_client: APIClient, method: str, path: str) -> None:
    """Spec 10.1: zła metoda daje 405, także w chronionym endpoincie bez tokena."""
    assert_error(api_client.generic(method, path), 405, "Method Not Allowed")


@pytest.mark.parametrize("is_active", [True, False], ids=["active_user", "inactive_user"])
def test_wrong_method_with_token_returns_method_not_allowed(api_client: APIClient, user: User, access_token: str, is_active: bool) -> None:
    """Spec 10.1: zła metoda z poprawnym tokenem też daje 405, niezależnie od stanu konta."""
    User.objects.filter(pk=user.pk).update(is_active=is_active)
    response = api_client.post(ME_PATH, {}, format="json", headers={"Authorization": f"Bearer {access_token}"})
    assert_error(response, 405, "Method Not Allowed")


@pytest.mark.parametrize(
    ("body", "content_type"),
    [
        pytest.param('{"email": "jan@example.com", ', "application/json", id="malformed_json"),
        pytest.param("[]", "application/json", id="list"),
        pytest.param("null", "application/json", id="null"),
        pytest.param("", "application/json", id="empty"),
        pytest.param("[" * 100_000 + "]" * 100_000, "application/json", id="deeply_nested"),
        pytest.param("email=jan%40example.com&password=Haslo-testowe-123", "application/x-www-form-urlencoded", id="form"),
        pytest.param("email", "text/plain", id="text"),
    ],
)
@pytest.mark.parametrize("path", [REGISTER_PATH, LOGIN_PATH])
def test_body_other_than_json_object_returns_invalid_data(api_client: APIClient, path: str, body: str, content_type: str) -> None:
    """KA-API-14: body, które nie jest obiektem JSON, daje 400, a nie 415 ani 500."""
    assert_error(api_client.generic("POST", path, body, content_type=content_type), 400, "Invalid request data")


def test_request_for_allowed_host_is_accepted(api_client: APIClient) -> None:
    """Backend odpowiada pod hostem z DJANGO_ALLOWED_HOSTS."""
    assert api_client.get("/health", headers={"Host": "backend.example.com"}).status_code == 200


def test_request_for_unknown_host_returns_bad_request(api_client: APIClient) -> None:
    """KA-API-14: request z hostem spoza DJANGO_ALLOWED_HOSTS dostaje 400 w formacie z kontraktu."""
    assert_error(api_client.get("/api/v1/auth/login", headers={"Host": "obcy.example.com"}), 400, "Invalid request data")


def test_client_accepting_only_html_gets_error_in_json(api_client: APIClient) -> None:
    """Spec 10.1: API nie ma odpowiedzi w HTML, więc taki klient dostaje 406 w formacie z kontraktu."""
    assert_error(api_client.get("/health", headers={"Accept": "text/html"}), 406, "Not Acceptable")


@pytest.mark.usefixtures("unreachable_database")
class TestUnhandledError:
    """Logowanie przy niedostępnej bazie, czyli wyjątek, którego nikt nie obsługuje."""

    @pytest.fixture
    def api_client(self) -> APIClient:
        """Daje klienta, który zwraca odpowiedź 500, zamiast rzucać wyjątek z widoku."""
        return APIClient(raise_request_exception=False)

    def test_hides_details_of_error(self, api_client: APIClient) -> None:
        """Spec 10.1: nieobsłużony błąd daje 500 ze stałą treścią, bez powodu, który jest w logu."""
        assert_error(api_client.post(LOGIN_PATH, CREDENTIALS, format="json"), 500, "Internal server error")

    def test_has_cors_header(self, api_client: APIClient) -> None:
        """Nagłówek CORS jest też przy 500, bo bez niego przeglądarka pokazuje brak połączenia zamiast błędu serwera."""
        response = api_client.post(LOGIN_PATH, CREDENTIALS, format="json", headers={"Origin": FRONTEND_ORIGIN})
        assert response.status_code == 500
        assert response.headers["Access-Control-Allow-Origin"] == FRONTEND_ORIGIN


class TestCors:
    """Z API może korzystać w przeglądarce tylko frontend projektu."""

    def test_preflight_allows_frontend(self, api_client: APIClient) -> None:
        """Preflight z adresu frontendu przepuszcza tylko metody i nagłówki z kontraktu."""
        response = api_client.options(ME_PATH, headers={"Origin": FRONTEND_ORIGIN, **PREFLIGHT_HEADERS})
        assert response.status_code == 200
        assert response.headers["Access-Control-Allow-Origin"] == FRONTEND_ORIGIN
        assert response.headers["Access-Control-Allow-Methods"] == "GET, POST, OPTIONS"
        assert response.headers["Access-Control-Allow-Headers"] == "authorization, content-type"

    @pytest.mark.parametrize("path", ["/health", "/nie-ma"])
    def test_response_for_frontend_has_cors_header(self, api_client: APIClient, path: str) -> None:
        """Odpowiedź dla frontendu ma nagłówek CORS, także gdy jest błędem."""
        assert api_client.get(path, headers={"Origin": FRONTEND_ORIGIN}).headers["Access-Control-Allow-Origin"] == FRONTEND_ORIGIN

    def test_foreign_origin_gets_no_cors_headers(self, api_client: APIClient) -> None:
        """Obcy adres nie dostaje nagłówków CORS ani w odpowiedzi, ani w preflighcie."""
        headers = {"Origin": FOREIGN_ORIGIN}
        for response in (api_client.get("/health", headers=headers), api_client.options(ME_PATH, headers={**headers, **PREFLIGHT_HEADERS})):
            assert not [name for name in response.headers if name.lower().startswith("access-control-")]

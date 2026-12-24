from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
from threading import Barrier
from typing import Any

import pytest
from django.contrib.auth.hashers import PBKDF2PasswordHasher
from django.db import connection
from pytest_django.fixtures import Settings
from rest_framework.test import APIClient

from tests.assertions import assert_error
from tests.conftest import CREDENTIALS, EMAIL, EMAIL_WITH_254_CHARACTERS, LOGIN_PATH, ME_PATH, PASSWORD, REGISTER_PATH, REGISTRATION, USERNAME
from users.models import User
from users.services import register_user
from users.tokens import create_access_token

OTHER_EMAIL = "inny@example.com"


@pytest.mark.django_db
class TestRegister:
    """POST /api/v1/auth/register, spec 10.5."""

    def test_returns_created_user(self, api_client: APIClient) -> None:
        """KA-API-07: rejestracja zwraca 201 i użytkownika z kontraktu."""
        response = api_client.post(REGISTER_PATH, REGISTRATION, format="json")
        assert response.status_code == 201
        assert response.json() == {"id": User.objects.get().pk, "username": USERNAME, "email": EMAIL, "is_active": True}

    def test_stores_password_as_hash(self, api_client: APIClient) -> None:
        """KA-DATA-03: w bazie jest hash, który pasuje do hasła, a nie samo hasło."""
        api_client.post(REGISTER_PATH, REGISTRATION, format="json")
        user = User.objects.get()
        assert PASSWORD not in user.password
        assert user.check_password(PASSWORD)

    @pytest.mark.parametrize("fields", [{}, {"username": None}], ids=["missing", "null"])
    def test_returns_null_without_username(self, api_client: APIClient, fields: dict[str, None]) -> None:
        """KA-API-07: bez nazwy użytkownika pole username ma wartość null."""
        response = api_client.post(REGISTER_PATH, {**CREDENTIALS, **fields}, format="json")
        assert response.status_code == 201
        assert response.json() == {"id": User.objects.get().pk, "username": None, "email": EMAIL, "is_active": True}

    def test_accepts_many_users_without_username(self, api_client: APIClient) -> None:
        """Brak nazwy to null, więc nie narusza unikalności przy kolejnym koncie."""
        assert api_client.post(REGISTER_PATH, CREDENTIALS, format="json").status_code == 201
        assert api_client.post(REGISTER_PATH, {**CREDENTIALS, "email": OTHER_EMAIL}, format="json").status_code == 201

    def test_ignores_fields_outside_contract(self, api_client: APIClient) -> None:
        """Spec 10.1: is_active i id wysłane przy rejestracji nic nie zmieniają."""
        response = api_client.post(REGISTER_PATH, {**REGISTRATION, "is_active": False, "id": 0}, format="json")
        assert response.status_code == 201
        user = User.objects.get()
        assert user.pk != 0
        assert response.json() == {"id": user.pk, "username": USERNAME, "email": EMAIL, "is_active": True}

    def test_accepts_longest_values(self, api_client: APIClient) -> None:
        """Spec 10.1: najdłuższe dozwolone wartości mieszczą się w kolumnach bazy."""
        registration = {"email": EMAIL_WITH_254_CHARACTERS, "password": "x" * 128, "username": "u" * 64}
        assert api_client.post(REGISTER_PATH, registration, format="json").status_code == 201

    def test_ignores_token(self, api_client: APIClient) -> None:
        """Nieważny token w nagłówku nie przeszkadza w rejestracji."""
        assert api_client.post(REGISTER_PATH, REGISTRATION, format="json", headers={"Authorization": "Bearer niewazny"}).status_code == 201

    def test_stores_email_in_lowercase(self, api_client: APIClient) -> None:
        """Spec 10.1: email jest zapisywany małymi literami, także przed znakiem @."""
        response = api_client.post(REGISTER_PATH, {**REGISTRATION, "email": EMAIL.upper()}, format="json")
        assert response.status_code == 201
        assert response.json() == {"id": User.objects.get().pk, "username": USERNAME, "email": EMAIL, "is_active": True}

    @pytest.mark.parametrize("changes", [{"email": "bez-malpy"}, {"password": "x" * 7}, {"username": "ab"}, {"password": 12345678}])
    def test_rejects_invalid_data(self, api_client: APIClient, changes: dict[str, Any]) -> None:
        """KA-API-08: naruszenie reguły pola daje 400 i nie tworzy konta."""
        assert_error(api_client.post(REGISTER_PATH, {**REGISTRATION, **changes}, format="json"), 400, "Invalid request data")
        assert not User.objects.exists()

    @pytest.mark.parametrize(
        "changes",
        [
            pytest.param({"username": "inna-nazwa"}, id="same_email"),
            pytest.param({"username": "inna-nazwa", "email": EMAIL.upper()}, id="same_email_in_uppercase"),
            pytest.param({"email": OTHER_EMAIL}, id="same_username"),
        ],
    )
    def test_rejects_existing_user(self, api_client: APIClient, user: User, changes: dict[str, str]) -> None:
        """KA-API-09: zajęty email albo zajęta nazwa użytkownika daje 409."""
        assert_error(api_client.post(REGISTER_PATH, {**REGISTRATION, **changes}, format="json"), 409, "User already exists")
        assert User.objects.get() == user


@pytest.mark.django_db(transaction=True)
def test_simultaneous_registrations_create_one_user(monkeypatch: pytest.MonkeyPatch) -> None:
    """KA-API-09: z dwóch rejestracji tego samego emaila na raz, np. po podwójnym kliknięciu, udaje się jedna."""
    both_ready_to_save = Barrier(2, timeout=10)
    original_save = User.save

    def save_together(user: User, **options: Any) -> None:
        """Czeka z zapisem na drugą rejestrację, więc sprawdzenie zajętego emaila przed zapisem niczego by nie wykryło."""
        both_ready_to_save.wait()
        original_save(user, **options)

    def register(username: str) -> int:
        """Wysyła rejestrację i zwraca status odpowiedzi."""
        try:
            return APIClient(raise_request_exception=False).post(REGISTER_PATH, {**CREDENTIALS, "username": username}, format="json").status_code
        finally:
            connection.close()

    monkeypatch.setattr(User, "save", save_together)
    with ThreadPoolExecutor(max_workers=2) as executor:
        status_codes = list(executor.map(register, ["pierwsza", "druga"]))

    assert sorted(status_codes) == [201, 409]
    assert User.objects.count() == 1


@pytest.mark.django_db
class TestLogin:
    """POST /api/v1/auth/login, spec 10.6."""

    def test_returns_token_of_user(self, api_client: APIClient, user: User) -> None:
        """KA-API-02: logowanie zwraca 200 i token, z którym /me zwraca zalogowanego użytkownika."""
        response = api_client.post(LOGIN_PATH, CREDENTIALS, format="json")
        assert response.status_code == 200
        body = response.json()
        assert body == {"access_token": body["access_token"], "token_type": "bearer"}
        assert api_client.get(ME_PATH, headers={"Authorization": f"Bearer {body['access_token']}"}).json()["id"] == user.pk

    @pytest.mark.usefixtures("user")
    def test_accepts_email_in_any_case(self, api_client: APIClient) -> None:
        """Spec 10.1: wielkość liter w emailu nie ma znaczenia przy logowaniu."""
        assert api_client.post(LOGIN_PATH, {**CREDENTIALS, "email": EMAIL.upper()}, format="json").status_code == 200

    def test_accepts_user_created_in_code(self, api_client: APIClient) -> None:
        """Email jest zapisywany małymi literami także wtedy, gdy konto zakłada np. skrypt, a nie API."""
        register_user(email=EMAIL.upper(), password=PASSWORD, username=None)
        assert api_client.post(LOGIN_PATH, CREDENTIALS, format="json").status_code == 200

    @pytest.mark.usefixtures("user")
    def test_ignores_token(self, api_client: APIClient) -> None:
        """Nieważny token w nagłówku nie przeszkadza w ponownym logowaniu."""
        assert api_client.post(LOGIN_PATH, CREDENTIALS, format="json", headers={"Authorization": "Bearer niewazny"}).status_code == 200

    def test_treats_spaces_as_part_of_password(self, api_client: APIClient) -> None:
        """Hasło ze spacjami na brzegach działa tylko w dokładnie tej postaci."""
        password = f" {PASSWORD} "
        assert api_client.post(REGISTER_PATH, {**REGISTRATION, "password": password}, format="json").status_code == 201
        assert api_client.post(LOGIN_PATH, {"email": EMAIL, "password": password}, format="json").status_code == 200
        assert_error(api_client.post(LOGIN_PATH, CREDENTIALS, format="json"), 401, "Invalid credentials")

    @pytest.mark.usefixtures("user")
    @pytest.mark.parametrize("changes", [{"password": "Zle-haslo-123"}, {"email": OTHER_EMAIL}], ids=["wrong_password", "unknown_email"])
    def test_rejects_wrong_credentials(self, api_client: APIClient, changes: dict[str, str]) -> None:
        """KA-API-03: złe hasło i nieznany email dają tę samą odpowiedź 401."""
        assert_error(api_client.post(LOGIN_PATH, {**CREDENTIALS, **changes}, format="json"), 401, "Invalid credentials")

    @pytest.mark.usefixtures("user")
    @pytest.mark.parametrize("changes", [{"password": "Zle-haslo-123"}, {"email": OTHER_EMAIL}], ids=["wrong_password", "unknown_email"])
    def test_hashes_password_once_for_every_failure(self, api_client: APIClient, monkeypatch: pytest.MonkeyPatch, changes: dict[str, str]) -> None:
        """Nieznany email kosztuje tyle samo co złe hasło, więc czas odpowiedzi nie zdradza, czy konto istnieje."""
        hashed_passwords: list[str] = []
        original_encode = PBKDF2PasswordHasher.encode

        def spy_encode(hasher: PBKDF2PasswordHasher, password: str, salt: str, iterations: int | None = None) -> str:
            """Zapamiętuje hasło i liczy prawdziwy hash."""
            hashed_passwords.append(password)
            return original_encode(hasher, password, salt, iterations)

        monkeypatch.setattr(PBKDF2PasswordHasher, "encode", spy_encode)
        credentials = {**CREDENTIALS, **changes}
        api_client.post(LOGIN_PATH, credentials, format="json")
        assert hashed_passwords == [credentials["password"]]

    def test_rejects_missing_password(self, api_client: APIClient) -> None:
        """KA-API-03: brak wymaganego pola daje 400."""
        assert_error(api_client.post(LOGIN_PATH, {"email": EMAIL}, format="json"), 400, "Invalid request data")

    def test_rejects_inactive_user(self, api_client: APIClient, user: User) -> None:
        """KA-API-12: wyłączone konto z dobrym hasłem dostaje 403 i nie dostaje tokena."""
        User.objects.filter(pk=user.pk).update(is_active=False)
        assert_error(api_client.post(LOGIN_PATH, CREDENTIALS, format="json"), 403, "Inactive user")

    def test_hides_inactive_user_behind_wrong_password(self, api_client: APIClient, user: User) -> None:
        """Spec 10.6: 403 jest tylko dla poprawnych danych, więc złe hasło do wyłączonego konta daje 401."""
        User.objects.filter(pk=user.pk).update(is_active=False)
        assert_error(api_client.post(LOGIN_PATH, {**CREDENTIALS, "password": "Zle-haslo-123"}, format="json"), 401, "Invalid credentials")


@pytest.mark.django_db
class TestCurrentUser:
    """GET /api/v1/auth/me, spec 10.7."""

    @pytest.mark.parametrize("scheme", ["Bearer", "bearer"])
    def test_returns_user_from_token(self, api_client: APIClient, user: User, access_token: str, scheme: str) -> None:
        """KA-API-05: poprawny token daje 200 i dane jego właściciela, a wielkość liter w nazwie schematu nie ma znaczenia."""
        response = api_client.get(ME_PATH, headers={"Authorization": f"{scheme} {access_token}"})
        assert response.status_code == 200
        assert response.json() == {"id": user.pk, "username": USERNAME, "email": EMAIL, "is_active": True}

    @pytest.mark.parametrize(
        "headers",
        [
            pytest.param({}, id="missing_header"),
            pytest.param({"Authorization": "Bearer"}, id="missing_token"),
            pytest.param({"Authorization": "Bearer to-nie-jest-token"}, id="malformed_token"),
        ],
    )
    def test_rejects_request_without_valid_token(self, api_client: APIClient, headers: dict[str, str]) -> None:
        """KA-API-04: brak tokena i zły token dają 401."""
        assert_error(api_client.get(ME_PATH, headers=headers), 401, "Not authenticated")

    def test_rejects_valid_token_with_other_scheme(self, api_client: APIClient, access_token: str) -> None:
        """KA-API-04: poprawny token działa tylko ze schematem Bearer."""
        assert_error(api_client.get(ME_PATH, headers={"Authorization": f"Basic {access_token}"}), 401, "Not authenticated")

    def test_rejects_expired_token(self, api_client: APIClient, user: User, settings: Settings) -> None:
        """KA-API-04: wygasły token istniejącego użytkownika daje 401."""
        settings.JWT_LIFETIME = timedelta(seconds=-1)
        response = api_client.get(ME_PATH, headers={"Authorization": f"Bearer {create_access_token(user)}"})
        assert_error(response, 401, "Not authenticated")

    def test_rejects_token_of_deleted_user(self, api_client: APIClient, user: User, access_token: str) -> None:
        """KA-API-04: token użytkownika, którego już nie ma, daje 401."""
        User.objects.filter(pk=user.pk).delete()
        assert_error(api_client.get(ME_PATH, headers={"Authorization": f"Bearer {access_token}"}), 401, "Not authenticated")

    def test_rejects_user_deactivated_after_login(self, api_client: APIClient, user: User, access_token: str) -> None:
        """KA-API-13: konto wyłączone po wydaniu tokena traci dostęp od następnego żądania."""
        User.objects.filter(pk=user.pk).update(is_active=False)
        assert_error(api_client.get(ME_PATH, headers={"Authorization": f"Bearer {access_token}"}), 403, "Inactive user")

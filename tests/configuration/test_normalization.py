import logging
import re

import pytest

from generator.common.errors import InvalidConfigurationError
from tests.configuration.helpers import get_secret_values, normalize_config, remove_field, set_field

ENV_VALUE_PATTERN = r"[A-Za-z0-9._-]{32,}"
SHARED_SECRET_NAME = "POSTGRES_PASSWORD"


def test_run_normalization_keeps_user_ports(config_data, ports_data, frontend_manifest_data, backend_db_manifest_data):
    """Sprawdza, czy port podany przez użytkownika dla istniejącej części zostaje bez zmian (arch 10.6)."""
    normalized_config = normalize_config({**config_data, "ports": ports_data}, frontend_manifest_data, backend_db_manifest_data)

    assert normalized_config.ports == ports_data


@pytest.mark.parametrize("ports", [{}, {"backend": None}])
def test_run_normalization_fills_missing_or_null_port_from_manifest(config_data, frontend_manifest_data, backend_db_manifest_data, ports):
    """
    Sprawdza, czy część bez podanego portu dostaje port domyślny z manifestu packa, który jest jej właścicielem (arch 10.6, 10.8).
    Parametryzacja: brak wpisu w ports, port null.
    """
    normalized_config = normalize_config({**config_data, "ports": ports}, frontend_manifest_data, backend_db_manifest_data)

    assert normalized_config.ports == {**frontend_manifest_data["ports"], **backend_db_manifest_data["ports"]}


def test_run_normalization_keeps_user_secrets(config_data, envs_data, frontend_manifest_data, backend_db_manifest_data):
    """Sprawdza, czy sekret wymagany przez manifest i podany przez użytkownika zostaje z tą samą wartością (arch 10.7)."""
    normalized_config = normalize_config({**config_data, "envs": envs_data}, frontend_manifest_data, backend_db_manifest_data)

    assert get_secret_values(normalized_config.envs) == envs_data


def test_run_normalization_creates_env_section_for_each_existing_part(config_data, frontend_manifest_data, backend_db_manifest_data):
    """
    Sprawdza, czy każda istniejąca część ma sekcję zmiennych, nawet pustą, a część, która nie istnieje, nie ma jej wcale (arch 10.7).
    W teście pack frontendu ma puste required_envs, a pack backend-db nie deklaruje portu ani zmiennych database.
    """
    frontend_manifest_data["required_envs"] = {}
    remove_field(backend_db_manifest_data, "ports.database")
    remove_field(backend_db_manifest_data, "required_envs.database")

    normalized_config = normalize_config(config_data, frontend_manifest_data, backend_db_manifest_data)

    assert {part: list(part_envs) for part, part_envs in normalized_config.envs.items()} == {"frontend": [], "backend": ["DJANGO_SECRET_KEY"]}


def test_run_normalization_takes_secrets_from_part_owner_manifest(config_data, frontend_manifest_data, backend_db_manifest_data):
    """Sprawdza, czy sekcja zmiennych każdej części ma dokładnie sekrety z required_envs manifestu właściciela tej części (arch 14.5.2)."""
    set_field(backend_db_manifest_data, "required_envs.backend", ["DJANGO_SECRET_KEY", "JWT_SIGNING_KEY"])
    required_envs = {**frontend_manifest_data["required_envs"], **backend_db_manifest_data["required_envs"]}

    normalized_config = normalize_config(config_data, frontend_manifest_data, backend_db_manifest_data)

    assert {part: set(part_envs) for part, part_envs in normalized_config.envs.items()} == {part: set(names) for part, names in required_envs.items()}


def test_run_normalization_generates_missing_secrets(config_data, frontend_manifest_data, backend_db_manifest_data):
    """Sprawdza, czy brakujący sekret wymagany przez manifest jest losowany i spełnia reguły wartości zmiennych środowiskowych (spec 5, arch 2.24)."""
    required_envs = {**frontend_manifest_data["required_envs"], **backend_db_manifest_data["required_envs"]}

    normalized_config = normalize_config(config_data, frontend_manifest_data, backend_db_manifest_data)
    envs = get_secret_values(normalized_config.envs)
    secret_values = [value for part_envs in envs.values() for value in part_envs.values()]

    assert {part: set(part_envs) for part, part_envs in envs.items()} == {part: set(names) for part, names in required_envs.items()}
    assert [value for value in secret_values if not re.fullmatch(ENV_VALUE_PATTERN, value)] == []


def test_run_normalization_ignores_port_for_not_existing_part(config_data, ports_data, frontend_manifest_data, backend_db_manifest_data, caplog):
    """
    Sprawdza, czy port podany dla części, której nie deklaruje żaden z wybranych packów, jest pomijany z ostrzeżeniem, a część nie powstaje (arch 2.3, 6.5, 10.6).
    W teście pack backend-db nie deklaruje portu ani zmiennych database, a konfiguracja podaje port dla database.
    """
    remove_field(backend_db_manifest_data, "ports.database")
    remove_field(backend_db_manifest_data, "required_envs.database")

    normalized_config = normalize_config({**config_data, "ports": ports_data}, frontend_manifest_data, backend_db_manifest_data)
    warnings = [record.getMessage() for record in caplog.records if record.levelno == logging.WARNING]

    assert normalized_config.ports == {"frontend": ports_data["frontend"], "backend": ports_data["backend"]}
    assert "database" not in normalized_config.envs
    assert len(warnings) == 1
    assert "database" in warnings[0]


@pytest.mark.parametrize(
    ("envs", "backend_db_manifest_overrides"),
    [
        ({"backend": {"UNUSED_KEY": "a" * 32}}, {}),
        ({"database": {"POSTGRES_PASSWORD": "a" * 32}}, {"ports": {"backend": 8000}, "required_envs": {"backend": ["DJANGO_SECRET_KEY"]}}),
    ],
)
def test_run_normalization_ignores_not_required_envs(config_data, frontend_manifest_data, backend_db_manifest_data, caplog, envs, backend_db_manifest_overrides):
    """
    Sprawdza, czy zmienna, której nie wymaga żaden z wybranych packów, jest pomijana z ostrzeżeniem (arch 6.5, 10.7).
    Parametryzacja: zmienna w istniejącej części, zmienna w części, która nie istnieje.
    """
    [(part, part_envs)] = envs.items()
    [env_name] = part_envs

    normalized_config = normalize_config({**config_data, "envs": envs}, frontend_manifest_data, {**backend_db_manifest_data, **backend_db_manifest_overrides})
    warnings = [record.getMessage() for record in caplog.records if record.levelno == logging.WARNING]

    assert env_name not in get_secret_values(normalized_config.envs).get(part, {})
    assert len(warnings) == 1
    assert env_name in warnings[0]


@pytest.mark.parametrize("database_envs", [{}, {SHARED_SECRET_NAME: "user-postgres-password-0123456789"}])
def test_run_normalization_ignores_secret_given_in_part_that_does_not_require_it(config_data, frontend_manifest_data, backend_db_manifest_data, caplog, database_envs):
    """
    Sprawdza, czy sekret podany w części, która go nie wymaga, jest pomijany z ostrzeżeniem i nie wpływa na część, która go wymaga (arch 10.7).
    Parametryzacja: database bez podanej wartości, database z inną wartością, która ma zostać bez błędu o różnych wartościach sekretu.
    """
    ignored_password = "ignored-postgres-password-0123456"
    envs = {"frontend": {SHARED_SECRET_NAME: ignored_password}, "database": database_envs}

    normalized_config = normalize_config({**config_data, "envs": envs}, frontend_manifest_data, backend_db_manifest_data)
    normalized_envs = get_secret_values(normalized_config.envs)
    warnings = [record.getMessage() for record in caplog.records if record.levelno == logging.WARNING]

    assert SHARED_SECRET_NAME not in normalized_envs["frontend"]
    assert normalized_envs["database"][SHARED_SECRET_NAME] != ignored_password
    assert database_envs.items() <= normalized_envs["database"].items()
    assert len(warnings) == 1
    assert "frontend" in warnings[0]


def test_run_normalization_keeps_structure_and_draws_new_secrets_per_run(config_data, frontend_manifest_data, backend_db_manifest_data):
    """Sprawdza, czy dwie normalizacje tej samej konfiguracji dają te same porty i nazwy zmiennych, ale różne wylosowane sekrety (arch 2.22, 2.24)."""
    first_config = normalize_config(config_data, frontend_manifest_data, backend_db_manifest_data)
    second_config = normalize_config(config_data, frontend_manifest_data, backend_db_manifest_data)
    first_envs = get_secret_values(first_config.envs)
    second_envs = get_secret_values(second_config.envs)

    assert second_config.ports == first_config.ports
    assert {part: set(part_envs) for part, part_envs in second_envs.items()} == {part: set(part_envs) for part, part_envs in first_envs.items()}
    assert [name for part, part_envs in first_envs.items() for name, value in part_envs.items() if second_envs[part][name] == value] == []


def test_run_normalization_generates_same_value_for_secret_shared_by_parts(config_data, frontend_manifest_data, backend_db_manifest_data):
    """
    Sprawdza, czy brakujący sekret o tej samej nazwie wymagany w kilku częściach dostaje we wszystkich tę samą wylosowaną wartość (arch 10.7).
    Przykład to hasło bazy wymagane przez części backend i database packa backend-db, jak w Django z PostgreSQL.
    """
    set_field(backend_db_manifest_data, "required_envs.backend", ["DJANGO_SECRET_KEY", SHARED_SECRET_NAME])

    normalized_config = normalize_config(config_data, frontend_manifest_data, backend_db_manifest_data)
    envs = get_secret_values(normalized_config.envs)

    assert envs["backend"][SHARED_SECRET_NAME] == envs["database"][SHARED_SECRET_NAME]


@pytest.mark.parametrize("given_part", ["backend", "database"])
def test_run_normalization_copies_secret_given_in_one_part_to_other_parts(config_data, frontend_manifest_data, backend_db_manifest_data, given_part):
    """
    Sprawdza, czy sekret podany przez użytkownika tylko w jednej części trafia z tą samą wartością do pozostałych części, które go wymagają (arch 10.7).
    Parametryzacja: hasło bazy podane w backend, hasło bazy podane w database, bo wynik nie może zależeć od kolejności części.
    """
    set_field(backend_db_manifest_data, "required_envs.backend", ["DJANGO_SECRET_KEY", SHARED_SECRET_NAME])
    password = "user-postgres-password-0123456789"

    normalized_config = normalize_config({**config_data, "envs": {given_part: {SHARED_SECRET_NAME: password}}}, frontend_manifest_data, backend_db_manifest_data)
    envs = get_secret_values(normalized_config.envs)

    assert [envs["backend"][SHARED_SECRET_NAME], envs["database"][SHARED_SECRET_NAME]] == [password, password]


def test_run_normalization_raises_on_different_values_of_shared_secret(config_data, frontend_manifest_data, backend_db_manifest_data):
    """
    Sprawdza, czy różne wartości tego samego sekretu podane w kilku częściach kończą się błędem InvalidConfigurationError z nazwą sekretu w komunikacie (arch 10.7).
    Komunikat nie może zawierać wartości sekretów, bo błędy trafiają do logów.
    """
    set_field(backend_db_manifest_data, "required_envs.backend", ["DJANGO_SECRET_KEY", SHARED_SECRET_NAME])
    passwords = {"backend": "user-postgres-password-0123456789", "database": "user-postgres-password-other-0123"}
    envs = {part: {SHARED_SECRET_NAME: password} for part, password in passwords.items()}

    with pytest.raises(InvalidConfigurationError) as pr:
        normalize_config({**config_data, "envs": envs}, frontend_manifest_data, backend_db_manifest_data)

    assert SHARED_SECRET_NAME in pr.value.reason
    assert [password for password in passwords.values() if password in pr.value.reason] == []


def test_run_normalization_does_not_log_secret_values(config_data, envs_data, frontend_manifest_data, backend_db_manifest_data, caplog):
    """Sprawdza, czy log DEBUG ze znormalizowaną konfiguracją nie zawiera wartości sekretów, ani podanych przez użytkownika, ani wylosowanych, bo logi trafiają też do pliku."""
    caplog.set_level(logging.DEBUG)
    remove_field(envs_data, "database")

    normalized_config = normalize_config({**config_data, "envs": envs_data}, frontend_manifest_data, backend_db_manifest_data)
    secrets = [(name, value) for part_envs in get_secret_values(normalized_config.envs).values() for name, value in part_envs.items()]

    assert [name for name, _ in secrets if name not in caplog.text] == []
    assert [value for _, value in secrets if value in caplog.text] == []

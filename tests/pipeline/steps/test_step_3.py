import codecs

import pytest

from generator.common.errors import GeneratorError
from generator.common.schema import ProjectPart
from generator.pipeline.steps.step_3 import Step3
from tests.pipeline.steps.helpers import read_env, unwrap_secrets

BACKEND_ENV_EXAMPLE = b"AUTH__SECRET_KEY=CHANGE_ME\n"
BACKEND_ENV_LOCAL_EXAMPLE = """ENVIRONMENT=local

# Frontend origins on the local machine
API__CORS_ORIGINS='["http://localhost:{{FRONTEND_PORT}}"]'
AUTH__ALGORITHM="HS256"
AUTH__TOKEN_LIFETIME_MIN=60
"""
FRONTEND_ENV_LOCAL_EXAMPLE = "NUXT_PUBLIC_API_BASE=http://localhost:{{BACKEND_PORT}}/api/v1\n"
ENV_FILES_WRITTEN_BY_STEP = [".env", ".env.example", "backend/.env", "frontend/.env", "backend/.env.local.example", "backend/.env.local"]


@pytest.mark.parametrize("file_name", [".env", ".env.example"])
def test_write_env_files_writes_root_env_files_with_ports_of_project_parts(env_staging_dir, plan_ports, plan_envs, file_name):
    """
    Sprawdza, czy krok 3 zapisuje w roocie projektu główny .env i .env.example z portami części projektu w postaci <CZĘŚĆ>_PORT i bez sekretów (arch 14.5.1, 14.5.5, KA-DOCKER-03).
    Porty są inne niż domyślne z manifestów, więc widać, że pochodzą z planu generacji.
    """
    Step3(plan_ports, plan_envs).write_env_files()

    assert read_env(env_staging_dir / file_name) == {"BACKEND_PORT": "8001", "FRONTEND_PORT": "3001"}


def test_write_env_files_writes_part_env_with_its_secrets(env_staging_dir, plan_ports, plan_envs):
    """Sprawdza, czy .env części zawiera tylko sekrety tej części z planu generacji, bez portów (arch 14.5.2, 14.5.5)."""
    Step3(plan_ports, plan_envs).write_env_files()

    assert read_env(env_staging_dir / "backend/.env") == unwrap_secrets(plan_envs[ProjectPart.BACKEND])


def test_write_env_files_writes_empty_part_env_when_part_has_no_secrets(env_staging_dir, plan_ports, plan_envs):
    """
    Sprawdza, czy część bez sekretów, jak frontend Nuxta, dostaje pusty .env (arch 10.7, 14.5.1, KA-DOCKER-03).
    Każda istniejąca część ma w planie swoją sekcję zmiennych, nawet pustą, a każda część projektu musi mieć plik .env.
    """
    Step3(plan_ports, plan_envs).write_env_files()

    assert read_env(env_staging_dir / "frontend/.env") == {}


def test_write_env_files_leaves_part_env_example_unchanged(env_staging_dir, plan_ports, plan_envs):
    """Sprawdza, czy krok 3 nie zmienia .env.example części, który krok 2 skopiował 1:1 z template packa (arch 14.5.3)."""
    env_example = env_staging_dir / "backend/.env.example"
    env_example.write_bytes(BACKEND_ENV_EXAMPLE)

    Step3(plan_ports, plan_envs).write_env_files()

    assert env_example.read_bytes() == BACKEND_ENV_EXAMPLE


@pytest.mark.parametrize("file_name", [".env.local.example", ".env.local"])
def test_write_env_files_replaces_port_tokens_in_env_local_example_of_each_part(env_staging_dir, plan_ports, plan_envs, file_name):
    """
    Sprawdza, czy w .env.local.example każdej części, która go ma, krok 3 podmienia tokeny portów na porty z planu, a resztę treści zostawia bez zmian, i tworzy .env.local jako jego kopię (arch 14.5.4, 14.5.5).
    Backend potrzebuje portu frontendu do listy originów CORS, a frontend portu backendu do adresu API.
    Treść backendu jest jak w packu FastAPI, z pustą linią, komentarzem i cudzysłowami, które zgubiłoby parsowanie pliku do słownika.
    """
    (env_staging_dir / "backend/.env.local.example").write_text(BACKEND_ENV_LOCAL_EXAMPLE, encoding="utf-8")
    (env_staging_dir / "frontend/.env.local.example").write_text(FRONTEND_ENV_LOCAL_EXAMPLE, encoding="utf-8")

    Step3(plan_ports, plan_envs).write_env_files()

    assert (env_staging_dir / "backend" / file_name).read_text(encoding="utf-8") == BACKEND_ENV_LOCAL_EXAMPLE.replace("{{FRONTEND_PORT}}", "3001")
    assert (env_staging_dir / "frontend" / file_name).read_text(encoding="utf-8") == FRONTEND_ENV_LOCAL_EXAMPLE.replace("{{BACKEND_PORT}}", "8001")


def test_write_env_files_does_not_create_env_local_in_part_without_env_local_example(env_staging_dir, plan_ports, plan_envs):
    """Sprawdza, czy część, której template pack nie ma .env.local.example, jak obecny pack Nuxta, nie dostaje ani .env.local, ani .env.local.example (arch 14.5.4)."""
    (env_staging_dir / "backend/.env.local.example").write_text(BACKEND_ENV_LOCAL_EXAMPLE, encoding="utf-8")

    Step3(plan_ports, plan_envs).write_env_files()

    assert not (env_staging_dir / "frontend/.env.local").exists()
    assert not (env_staging_dir / "frontend/.env.local.example").exists()


def test_write_env_files_writes_database_port_when_project_has_database(database_env_staging_dir, plan_ports_with_database, plan_envs_with_database):
    """Sprawdza, czy w kombinacji z bazą danych, jak Nuxt + Django z PostgreSQL, główny .env zawiera też port części database (arch 13.4, 14.5.1)."""
    Step3(plan_ports_with_database, plan_envs_with_database).write_env_files()

    assert read_env(database_env_staging_dir / ".env") == {"BACKEND_PORT": "8001", "FRONTEND_PORT": "3001", "DATABASE_PORT": "5433"}


def test_write_env_files_writes_env_of_each_part_when_project_has_database(database_env_staging_dir, plan_ports_with_database, plan_envs_with_database):
    """
    Sprawdza, czy w kombinacji z bazą danych krok 3 zapisuje też .env części database, a sekret wymagany przez backend i database trafia do .env obu części (arch 10.7, 14.5.2).
    Plan ma hasło bazy w backendzie i database z tą samą wartością, jak po normalizacji.
    """
    Step3(plan_ports_with_database, plan_envs_with_database).write_env_files()

    assert read_env(database_env_staging_dir / "backend/.env") == unwrap_secrets(plan_envs_with_database[ProjectPart.BACKEND])
    assert read_env(database_env_staging_dir / "database/.env") == unwrap_secrets(plan_envs_with_database[ProjectPart.DATABASE])


@pytest.mark.parametrize("project_part", [pytest.param(ProjectPart.BACKEND, id="owner"), pytest.param(ProjectPart.FRONTEND, id="not_owner")])
def test_write_env_files_replaces_database_port_token_when_project_has_database(database_env_staging_dir, plan_ports_with_database, plan_envs_with_database, project_part):
    """
    Sprawdza, czy w kombinacji z bazą danych krok 3 podmienia token {{DATABASE_PORT}} w .env.local.example części, która go używa (arch 14.5.5).
    Każdy template pack może używać każdego tokenu, więc parametryzacja: backend Django, którego pack jest właścicielem części database, i frontend, którego pack nim nie jest.
    """
    env_local_example_path = database_env_staging_dir / project_part / ".env.local.example"
    env_local_example_path.write_text("DATABASE_HOST=localhost\nDATABASE_PORT={{DATABASE_PORT}}\n", encoding="utf-8")

    Step3(plan_ports_with_database, plan_envs_with_database).write_env_files()

    assert env_local_example_path.read_text(encoding="utf-8") == "DATABASE_HOST=localhost\nDATABASE_PORT=5433\n"


@pytest.mark.parametrize(
    ("env_local_example", "leftover_token"),
    [
        pytest.param("API__CORS_ORIGINS='[\"http://localhost:{{FRONTEND_PROT}}\"]'\n", "{{FRONTEND_PROT}}", id="typo"),
        pytest.param("DATABASE_PORT={{DATABASE_PORT}}\n", "{{DATABASE_PORT}}", id="part_not_in_project"),
    ],
)
def test_write_env_files_raises_generator_error_with_leftover_token_and_its_file(env_staging_dir, plan_ports, plan_envs, env_local_example, leftover_token):
    """
    Sprawdza, czy {{...}}, który został w .env.local.example po podmianie, kończy krok 3 błędem GeneratorError z tym tokenem i ścieżką pliku, żeby autor packa wiedział, co poprawić (arch 7.4, 14.5.5).
    Parametryzacja: literówka w nazwie tokenu, token części database w kombinacji bez bazy danych, jak Nuxt + FastAPI.
    """
    env_local_example_path = env_staging_dir / "backend/.env.local.example"
    env_local_example_path.write_text(env_local_example, encoding="utf-8")

    with pytest.raises(GeneratorError) as pr:
        Step3(plan_ports, plan_envs).write_env_files()

    assert leftover_token in str(pr.value)
    assert str(env_local_example_path) in str(pr.value)


def test_write_env_files_writes_env_files_with_lf_line_endings(env_staging_dir, plan_ports, plan_envs):
    """
    Sprawdza, czy krok 3 zapisuje wszystkie swoje pliki środowiskowe z końcami linii LF, także .env.local.example, który w packu ma końce linii CRLF (arch 14.5.1).
    CRLF ma np. .env.local.example w repozytorium generatora pobranym na Windowsie.
    Pliki są czytane bajtowo, bo tryb tekstowy zamienia CRLF na LF i ukryłby problem.
    """
    (env_staging_dir / "backend/.env.local.example").write_bytes(BACKEND_ENV_LOCAL_EXAMPLE.replace("\n", "\r\n").encode("utf-8"))

    Step3(plan_ports, plan_envs).write_env_files()

    assert [path for path in ENV_FILES_WRITTEN_BY_STEP if b"\r" in (env_staging_dir / path).read_bytes()] == []


def test_write_env_files_raises_generator_error_with_path_of_env_local_example_not_in_utf8(env_staging_dir, plan_ports, plan_envs):
    """
    Sprawdza, czy .env.local.example w innym kodowaniu niż UTF-8 kończy krok 3 błędem GeneratorError ze ścieżką pliku, a nie surowym błędem dekodowania (arch 7.4, 14.5.4).
    Autor packa zapisuje plik z polskim komentarzem w cp1250, np. w edytorze na Windowsie z domyślnym kodowaniem systemu.
    """
    env_local_example_path = env_staging_dir / "backend/.env.local.example"
    env_local_example_path.write_bytes("# Lokalne ustawienia, zmień port frontendu\nAPI__CORS_ORIGINS='[\"http://localhost:{{FRONTEND_PORT}}\"]'\n".encode("cp1250"))

    with pytest.raises(GeneratorError) as pr:
        Step3(plan_ports, plan_envs).write_env_files()

    assert str(env_local_example_path) in str(pr.value)


def test_write_env_files_strips_bom_from_env_local_example(env_staging_dir, plan_ports, plan_envs):
    """
    Sprawdza, czy BOM z początku .env.local.example nie trafia ani do .env.local.example, ani do .env.local w stagingu (arch 14.5.4).
    BOM dodaje np. Notatnik albo PowerShell 5 przy zapisie w UTF-8.
    Pliki są czytane bajtowo, bo odczyt tekstowy mógłby ukryć BOM.
    """
    (env_staging_dir / "backend/.env.local.example").write_bytes(BACKEND_ENV_LOCAL_EXAMPLE.encode("utf-8-sig"))

    Step3(plan_ports, plan_envs).write_env_files()

    assert [path for path in ["backend/.env.local.example", "backend/.env.local"] if (env_staging_dir / path).read_bytes().startswith(codecs.BOM_UTF8)] == []


def test_write_env_files_replaces_every_occurrence_of_port_token(env_staging_dir, plan_ports, plan_envs):
    """
    Sprawdza, czy krok 3 podmienia każde wystąpienie tego samego tokenu, a nie tylko pierwsze.
    Backend Django potrzebuje portu frontendu w dwóch zmiennych: w originach CORS i w zaufanych originach CSRF.
    """
    env_local_example = "CORS_ALLOWED_ORIGINS=http://localhost:{{FRONTEND_PORT}}\nCSRF_TRUSTED_ORIGINS=http://localhost:{{FRONTEND_PORT}}\n"
    (env_staging_dir / "backend/.env.local.example").write_text(env_local_example, encoding="utf-8")

    Step3(plan_ports, plan_envs).write_env_files()

    assert (env_staging_dir / "backend/.env.local.example").read_text(encoding="utf-8") == "CORS_ALLOWED_ORIGINS=http://localhost:3001\nCSRF_TRUSTED_ORIGINS=http://localhost:3001\n"


def test_write_env_files_keeps_variable_references_in_env_local_example(env_staging_dir, plan_ports, plan_envs):
    """
    Sprawdza, czy odwołanie do innej zmiennej w postaci ${...} nie jest traktowane jak pozostały token i zostaje w .env.local.example bez zmian.
    Autor packa może złożyć adres z innej zmiennej, bo python-dotenv, z którego korzysta pydantic-settings, rozwija takie odwołania.
    """
    env_local_example = "API__BASE_URL=http://localhost:{{BACKEND_PORT}}\nAPI__DOCS_URL=${API__BASE_URL}/docs\n"
    (env_staging_dir / "backend/.env.local.example").write_text(env_local_example, encoding="utf-8")

    Step3(plan_ports, plan_envs).write_env_files()

    assert (env_staging_dir / "backend/.env.local.example").read_text(encoding="utf-8") == "API__BASE_URL=http://localhost:8001\nAPI__DOCS_URL=${API__BASE_URL}/docs\n"

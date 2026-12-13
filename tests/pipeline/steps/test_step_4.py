import codecs

import pytest
import yaml

from generator.common.errors import GeneratorError
from generator.pipeline.steps.step_4 import Step4
from generator.registry.schema import TemplatePackType
from generator.settings.readme import README_INTRO, README_OUTRO
from tests.pipeline.steps.helpers import read_compose

pytestmark = pytest.mark.usefixtures("composed_staging_dir")

FRONTEND_COMPOSE = """services:
    frontend:
        build:
            context: ./frontend
        env_file:
            - frontend/.env
        ports:
            - "127.0.0.1:${FRONTEND_PORT:?FRONTEND_PORT is not set in the root .env}:3000"
"""
BACKEND_COMPOSE = """x-backend-runtime: &backend-runtime
    build:
        context: ./backend
        target: runtime
    env_file:
        - backend/.env
        - backend/.env.local
    volumes:
        - backend-data:/var/lib/backend

services:
    # Jednorazowa usługa migracji bazy danych
    migrate:
        <<: *backend-runtime
        command: ["python", "-m", "alembic", "upgrade", "head"]

    backend:
        <<: *backend-runtime
        depends_on:
            migrate:
                condition: service_completed_successfully
        ports:
            - "127.0.0.1:${BACKEND_PORT:?BACKEND_PORT is not set in the root .env}:8000"

    backend-test:
        build:
            context: ./backend
            target: test
        profiles: ["test"]

volumes:
    backend-data:
"""
MINIMAL_FRONTEND_COMPOSE = "services:\n    frontend:\n        build: ./frontend\n"
MINIMAL_BACKEND_COMPOSE = "services:\n    backend:\n        build: ./backend\n"
FRONTEND_README_TEXT = "## Frontend\n\nCzęść frontendowa w Nuxcie, szczegóły w frontend/README.md."
BACKEND_README_TEXT = "## Backend\n\nCzęść backendowa w FastAPI, szczegóły w backend/README.md."
INTRO_TEXT = README_INTRO.rstrip("\n")
OUTRO_TEXT = README_OUTRO.rstrip("\n")
CONTRIBUTIONS: dict[TemplatePackType, dict[str, str]] = {
    TemplatePackType.FRONTEND: {"docker-compose.yml": FRONTEND_COMPOSE, "README.md": FRONTEND_README_TEXT + "\n"},
    TemplatePackType.BACKEND_DB: {"docker-compose.yml": BACKEND_COMPOSE, "README.md": BACKEND_README_TEXT + "\n"},
}
FILES_WRITTEN_BY_STEP = ["README.md", "docker-compose.yml", ".gitignore"]


def test_write_composed_files_writes_gitignore_with_env_and_env_local_patterns(composed_staging_dir, contribution_packs, contribution_files_factory):
    """
    Sprawdza, czy krok 4 zapisuje w roocie projektu .gitignore z dwoma wzorcami: .env i .env.local (arch 7.2, 14.6).
    Wzorce są porównywane linia po linii, bo docs nie ustalają ich kolejności ani znaku nowej linii na końcu pliku.
    """
    Step4(contribution_files_factory(contribution_packs, CONTRIBUTIONS), contribution_packs).write_composed_files()

    lines = (composed_staging_dir / ".gitignore").read_text(encoding="utf-8").splitlines()
    assert sorted(line for line in lines if line) == [".env", ".env.local"]


def test_write_composed_files_writes_readme_from_intro_contributions_and_outro_in_order(composed_staging_dir, contribution_packs, contribution_files_factory):
    """
    Sprawdza, czy README.md składa się ze wstępu, contribution frontendu, contribution backend-db stacka i zakończenia w tej kolejności (arch 11.5, 14.3, KA-OUT-03).
    Fragmenty są połączone jedną pustą linią, a plik kończy się jednym znakiem nowej linii.
    Contributions są po polsku, jak w prawdziwych packach, więc widać też, że plik jest zapisany w UTF-8.
    """
    Step4(contribution_files_factory(contribution_packs, CONTRIBUTIONS), contribution_packs).write_composed_files()

    assert (composed_staging_dir / "README.md").read_text(encoding="utf-8") == f"{INTRO_TEXT}\n\n{FRONTEND_README_TEXT}\n\n{BACKEND_README_TEXT}\n\n{OUTRO_TEXT}\n"


def test_write_composed_files_skips_template_pack_without_readme_contribution(composed_staging_dir, contribution_packs, contribution_files_factory):
    """Sprawdza, czy template pack bez contribution do README.md, jak obecny pack Nuxta, jest pomijany, a kolejność pozostałych fragmentów zostaje zachowana (arch 14.3)."""
    contributions = {**CONTRIBUTIONS, TemplatePackType.FRONTEND: {"docker-compose.yml": FRONTEND_COMPOSE}}

    Step4(contribution_files_factory(contribution_packs, contributions), contribution_packs).write_composed_files()

    assert (composed_staging_dir / "README.md").read_text(encoding="utf-8") == f"{INTRO_TEXT}\n\n{BACKEND_README_TEXT}\n\n{OUTRO_TEXT}\n"


@pytest.mark.parametrize(
    ("beginning", "ending"),
    [
        pytest.param("", "", id="no_newline"),
        pytest.param("", "\n\n\n", id="trailing_empty_lines"),
        pytest.param("\n\n", "\n", id="leading_empty_lines"),
    ],
)
def test_write_composed_files_writes_same_readme_regardless_of_contribution_beginning_and_ending(composed_staging_dir, contribution_packs, contribution_files_factory, beginning, ending):
    """
    Sprawdza, czy krok 4 zdejmuje puste linie z początku i z końca contribution, więc README.md nie zależy od tego, jak autor template packa zaczął i zakończył swój plik (arch 14.3).
    Parametryzacja: plik bez znaku nowej linii na końcu, plik z kilkoma pustymi liniami na końcu i plik z pustymi liniami przed nagłówkiem, np. po usunięciu komentarza z początku pliku.
    """
    contributions = {
        TemplatePackType.FRONTEND: {"docker-compose.yml": FRONTEND_COMPOSE, "README.md": beginning + FRONTEND_README_TEXT + ending},
        TemplatePackType.BACKEND_DB: {"docker-compose.yml": BACKEND_COMPOSE, "README.md": beginning + BACKEND_README_TEXT + ending},
    }

    Step4(contribution_files_factory(contribution_packs, contributions), contribution_packs).write_composed_files()

    assert (composed_staging_dir / "README.md").read_text(encoding="utf-8") == f"{INTRO_TEXT}\n\n{FRONTEND_README_TEXT}\n\n{BACKEND_README_TEXT}\n\n{OUTRO_TEXT}\n"


@pytest.mark.parametrize("readme", [pytest.param("", id="empty"), pytest.param("\n  \n\t\n", id="whitespace_only")])
def test_write_composed_files_skips_blank_readme_contribution(composed_staging_dir, contribution_packs, contribution_files_factory, readme):
    """
    Sprawdza, czy contribution do README.md z samymi białymi znakami jest pomijana tak samo jak jej brak, bez dodatkowych pustych linii w miejscu pominiętego fragmentu (arch 14.3).
    Parametryzacja: pusty plik, np. utworzony na zapas przez autora packa, i plik z samymi pustymi liniami i wcięciami.
    """
    contributions = {**CONTRIBUTIONS, TemplatePackType.BACKEND_DB: {"docker-compose.yml": BACKEND_COMPOSE, "README.md": readme}}

    Step4(contribution_files_factory(contribution_packs, contributions), contribution_packs).write_composed_files()

    assert (composed_staging_dir / "README.md").read_text(encoding="utf-8") == f"{INTRO_TEXT}\n\n{FRONTEND_README_TEXT}\n\n{OUTRO_TEXT}\n"


def test_write_composed_files_writes_compose_with_services_and_volumes_of_both_packs_in_order(composed_staging_dir, contribution_packs, contribution_files_factory):
    """
    Sprawdza, czy docker-compose.yml zawiera usługi i wolumeny z contributions obu template packów, z usługami frontendu przed usługami backend-db stacka (arch 13.7.2, 14.3).
    Wolumen backend-data nie ma wartości, jak w packu FastAPI, więc nie może zniknąć jak pusta sekcja.
    Dane są porównywane po wczytaniu, a kolejność osobno, bo porównanie słowników jej nie sprawdza.
    """
    Step4(contribution_files_factory(contribution_packs, CONTRIBUTIONS), contribution_packs).write_composed_files()

    compose = read_compose(composed_staging_dir / "docker-compose.yml")
    assert compose["services"] == yaml.safe_load(FRONTEND_COMPOSE)["services"] | yaml.safe_load(BACKEND_COMPOSE)["services"]
    assert list(compose["services"]) == ["frontend", "migrate", "backend", "backend-test"]
    assert compose["volumes"] == {"backend-data": None}


def test_write_composed_files_writes_compose_sections_in_fixed_order(composed_staging_dir, contribution_packs, contribution_files_factory):
    """
    Sprawdza, czy sekcje docker-compose.yml mają stałą kolejność services, volumes, networks niezależnie od kolejności w contributions (arch 14.3).
    Contribution frontendu ma sieć przed usługami, a contribution backend-db stacka wolumen przed usługami.
    """
    contributions = {
        TemplatePackType.FRONTEND: {"docker-compose.yml": "networks:\n    web:\n\nservices:\n    frontend:\n        build: ./frontend\n        networks: [web]\n"},
        TemplatePackType.BACKEND_DB: {"docker-compose.yml": "volumes:\n    backend-data:\n\nservices:\n    backend:\n        build: ./backend\n"},
    }

    Step4(contribution_files_factory(contribution_packs, contributions), contribution_packs).write_composed_files()

    assert list(read_compose(composed_staging_dir / "docker-compose.yml")) == ["services", "volumes", "networks"]


def test_write_composed_files_does_not_write_empty_compose_section(composed_staging_dir, contribution_packs, contribution_files_factory):
    """
    Sprawdza, czy sekcja, której nie ma w żadnej contribution, nie trafia do docker-compose.yml, nawet jako pusta (arch 14.3).
    Żaden template pack nie definiuje sieci, jak w Nuxt + FastAPI.
    """
    Step4(contribution_files_factory(contribution_packs, CONTRIBUTIONS), contribution_packs).write_composed_files()

    assert list(read_compose(composed_staging_dir / "docker-compose.yml")) == ["services", "volumes"]


def test_write_composed_files_writes_anchored_values_expanded_without_x_keys(composed_staging_dir, contribution_packs, contribution_files_factory):
    """
    Sprawdza, czy klucze x- z contribution nie trafiają do docker-compose.yml, a wartości z kotwic YAML są rozwinięte w miejscach użycia, bez aliasów w pliku (arch 14.3).
    Contribution backend-db stacka ma kotwicę x-backend-runtime wstawianą przez <<, jak w packu FastAPI.
    """
    Step4(contribution_files_factory(contribution_packs, CONTRIBUTIONS), contribution_packs).write_composed_files()

    compose_path = composed_staging_dir / "docker-compose.yml"
    compose = read_compose(compose_path)
    assert "x-backend-runtime" not in compose
    assert compose["services"]["migrate"] == {
        "build": {"context": "./backend", "target": "runtime"},
        "env_file": ["backend/.env", "backend/.env.local"],
        "volumes": ["backend-data:/var/lib/backend"],
        "command": ["python", "-m", "alembic", "upgrade", "head"],
    }
    assert not any(isinstance(event, yaml.AliasEvent) for event in yaml.parse(compose_path.read_text(encoding="utf-8")))


def test_write_composed_files_does_not_copy_comments_from_compose_contribution(composed_staging_dir, contribution_packs, contribution_files_factory):
    """Sprawdza, czy komentarze z contribution nie trafiają do docker-compose.yml, bo generator zapisuje plik od nowa z wczytanych danych (arch 14.3)."""
    Step4(contribution_files_factory(contribution_packs, CONTRIBUTIONS), contribution_packs).write_composed_files()

    assert "Jednorazowa usługa migracji" not in (composed_staging_dir / "docker-compose.yml").read_text(encoding="utf-8")


@pytest.mark.parametrize("compose", [pytest.param("", id="empty"), pytest.param("# TODO: usługi części\n", id="comments_only")])
def test_write_composed_files_raises_generator_error_with_path_of_empty_compose_contribution(contribution_packs, contribution_files_factory, compose):
    """
    Sprawdza, czy pusta contribution do docker-compose.yml kończy krok 4 błędem GeneratorError ze ścieżką pliku (arch 7.4, 13.7.2, 14.3).
    Parametryzacja: pusty plik, jak obecny pack Django, i plik z samym komentarzem, który po wczytaniu też nie ma danych.
    """
    contributions = {**CONTRIBUTIONS, TemplatePackType.BACKEND_DB: {"docker-compose.yml": compose}}
    contribution_files = contribution_files_factory(contribution_packs, contributions)

    with pytest.raises(GeneratorError) as pr:
        Step4(contribution_files, contribution_packs).write_composed_files()

    assert str(contribution_files[TemplatePackType.BACKEND_DB].source_dir / "docker-compose.yml") in str(pr.value)


@pytest.mark.parametrize(
    "compose",
    [
        pytest.param('services:\n    backend:\n        ports:\n            - "127.0.0.1:8000:8000\n', id="unclosed_quote"),
        pytest.param("services:\n\tbackend:\n\t\tbuild: ./backend\n", id="tab_indentation"),
    ],
)
def test_write_composed_files_raises_generator_error_with_path_of_invalid_yaml_compose_contribution(contribution_packs, contribution_files_factory, compose):
    """
    Sprawdza, czy contribution do docker-compose.yml, która nie jest poprawnym YAML-em, kończy krok 4 błędem GeneratorError ze ścieżką pliku, a nie surowym błędem PyYAML (arch 7.4, 14.3).
    Parametryzacja: niezamknięty cudzysłów i wcięcia tabulatorem, np. z edytora z domyślnymi ustawieniami.
    """
    contributions = {**CONTRIBUTIONS, TemplatePackType.BACKEND_DB: {"docker-compose.yml": compose}}
    contribution_files = contribution_files_factory(contribution_packs, contributions)

    with pytest.raises(GeneratorError) as pr:
        Step4(contribution_files, contribution_packs).write_composed_files()

    assert str(contribution_files[TemplatePackType.BACKEND_DB].source_dir / "docker-compose.yml") in str(pr.value)


@pytest.mark.parametrize(
    ("root_key", "compose"),
    [
        pytest.param("version", 'version: "3.9"\n' + MINIMAL_BACKEND_COMPOSE, id="version"),
        pytest.param("secrets", MINIMAL_BACKEND_COMPOSE + "secrets:\n    api-key:\n        file: ./backend/api_key.txt\n", id="secrets"),
    ],
)
def test_write_composed_files_raises_generator_error_when_compose_contribution_has_other_root_key(contribution_packs, contribution_files_factory, root_key, compose):
    """
    Sprawdza, czy klucz w roocie contribution inny niż services, volumes, networks i x- kończy krok 4 błędem GeneratorError z nazwą template packa i tym kluczem (arch 7.4, 14.3).
    Parametryzacja: przestarzały klucz version, który wciąż jest w wielu przykładach Docker Compose, i sekcja secrets, którą Docker Compose obsługuje, ale generator nie scala.
    """
    contributions = {**CONTRIBUTIONS, TemplatePackType.BACKEND_DB: {"docker-compose.yml": compose}}

    with pytest.raises(GeneratorError) as pr:
        Step4(contribution_files_factory(contribution_packs, contributions), contribution_packs).write_composed_files()

    assert contribution_packs[TemplatePackType.BACKEND_DB].name in str(pr.value)
    assert root_key in str(pr.value)


@pytest.mark.parametrize(
    ("pack_type", "missing_service", "compose"),
    [
        pytest.param(TemplatePackType.FRONTEND, "frontend", "services:\n    web:\n        build: ./frontend\n", id="frontend"),
        pytest.param(TemplatePackType.BACKEND_DB, "backend", "services:\n    api:\n        build: ./backend\n", id="backend"),
    ],
)
def test_write_composed_files_raises_generator_error_when_compose_contribution_has_no_service_of_its_part(contribution_packs, contribution_files_factory, pack_type, missing_service, compose):
    """
    Sprawdza, czy contribution bez usługi o nazwie części, której template pack jest właścicielem, kończy krok 4 błędem GeneratorError z nazwą template packa i tej części (arch 7.4, 13.7.2, 14.3).
    Po tej nazwie generator rozpoznaje usługę części, np. backend, którego stan healthy sprawdza krok 7.
    Parametryzacja: usługa frontendu nazwana web i usługa backendu nazwana api, jak w wielu przykładach Docker Compose.
    """
    contributions = {**CONTRIBUTIONS, pack_type: {"docker-compose.yml": compose}}

    with pytest.raises(GeneratorError) as pr:
        Step4(contribution_files_factory(contribution_packs, contributions), contribution_packs).write_composed_files()

    assert contribution_packs[pack_type].name in str(pr.value)
    assert missing_service in str(pr.value)


def test_write_composed_files_raises_generator_error_when_backend_db_pack_owning_database_has_no_database_service(contribution_packs_with_database, contribution_files_factory):
    """
    Sprawdza, czy contribution packa backend-db, który deklaruje port części database, bez usługi database kończy krok 4 błędem GeneratorError z nazwą template packa i części database (arch 7.4, 13.4, 13.7.2).
    Usługa bazy jest nazwana db, jak w wielu przykładach z PostgreSQL.
    """
    contributions = {**CONTRIBUTIONS, TemplatePackType.BACKEND_DB: {"docker-compose.yml": MINIMAL_BACKEND_COMPOSE + "    db:\n        image: postgres:18\n"}}

    with pytest.raises(GeneratorError) as pr:
        Step4(contribution_files_factory(contribution_packs_with_database, contributions), contribution_packs_with_database).write_composed_files()

    assert contribution_packs_with_database[TemplatePackType.BACKEND_DB].name in str(pr.value)
    assert "database" in str(pr.value)


@pytest.mark.parametrize(
    ("extra", "name"),
    [
        pytest.param("    proxy:\n        image: nginx:1.29\n", "proxy", id="services"),
        pytest.param("volumes:\n    shared-cache:\n", "shared-cache", id="volumes"),
        pytest.param("networks:\n    internal:\n", "internal", id="networks"),
    ],
)
def test_write_composed_files_raises_generator_error_when_two_packs_define_same_name_in_section(contribution_packs, contribution_files_factory, extra, name):
    """
    Sprawdza, czy ta sama nazwa w tej samej sekcji u dwóch template packów kończy krok 4 błędem GeneratorError z nazwami obu packów i tą nazwą, zamiast po cichu nadpisać jedną z nich (arch 7.4, 14.3).
    Autorzy packów piszą je niezależnie, więc mogą wybrać tę samą ogólną nazwę, np. dla proxy, cache albo sieci wewnętrznej.
    Parametryzacja: każda z trzech sekcji, bo każda jest scalana osobno.
    """
    contributions = {
        TemplatePackType.FRONTEND: {"docker-compose.yml": MINIMAL_FRONTEND_COMPOSE + extra},
        TemplatePackType.BACKEND_DB: {"docker-compose.yml": MINIMAL_BACKEND_COMPOSE + extra},
    }

    with pytest.raises(GeneratorError) as pr:
        Step4(contribution_files_factory(contribution_packs, contributions), contribution_packs).write_composed_files()

    assert contribution_packs[TemplatePackType.FRONTEND].name in str(pr.value)
    assert contribution_packs[TemplatePackType.BACKEND_DB].name in str(pr.value)
    assert name in str(pr.value)


@pytest.mark.parametrize(
    ("file_name", "content"),
    [
        pytest.param("README.md", "## Backend\n\nCzęść backendowa w FastAPI.\n", id="readme"),
        pytest.param("docker-compose.yml", "# Usługi części backend\n" + MINIMAL_BACKEND_COMPOSE, id="compose"),
    ],
)
def test_write_composed_files_raises_generator_error_with_path_of_contribution_not_in_utf8(contribution_packs, contribution_files_factory, file_name, content):
    """
    Sprawdza, czy contribution w innym kodowaniu niż UTF-8 kończy krok 4 błędem GeneratorError ze ścieżką pliku, a nie surowym błędem dekodowania (arch 7.4, 14.3).
    Autor packa zapisuje plik z polskimi znakami w cp1250, np. w edytorze na Windowsie z domyślnym kodowaniem systemu.
    """
    contributions = {**CONTRIBUTIONS, TemplatePackType.BACKEND_DB: {**CONTRIBUTIONS[TemplatePackType.BACKEND_DB], file_name: content.encode("cp1250")}}
    contribution_files = contribution_files_factory(contribution_packs, contributions)

    with pytest.raises(GeneratorError) as pr:
        Step4(contribution_files, contribution_packs).write_composed_files()

    assert str(contribution_files[TemplatePackType.BACKEND_DB].source_dir / file_name) in str(pr.value)


def test_write_composed_files_strips_bom_from_readme_contribution(composed_staging_dir, contribution_packs, contribution_files_factory):
    """
    Sprawdza, czy BOM z początku contribution do README.md nie trafia do README.md projektu, gdzie byłby niewidocznym znakiem w środku pliku (arch 14.3).
    BOM dodaje np. Notatnik albo PowerShell 5 przy zapisie w UTF-8.
    Plik jest czytany bajtowo, bo odczyt tekstowy mógłby ukryć BOM.
    """
    readme = (BACKEND_README_TEXT + "\n").encode("utf-8-sig")
    contributions = {**CONTRIBUTIONS, TemplatePackType.BACKEND_DB: {**CONTRIBUTIONS[TemplatePackType.BACKEND_DB], "README.md": readme}}

    Step4(contribution_files_factory(contribution_packs, contributions), contribution_packs).write_composed_files()

    assert codecs.BOM_UTF8 not in (composed_staging_dir / "README.md").read_bytes()


def test_write_composed_files_writes_files_with_lf_line_endings(composed_staging_dir, contribution_packs, contribution_files_factory):
    """
    Sprawdza, czy krok 4 zapisuje README.md, docker-compose.yml i .gitignore z końcami linii LF, także z contributions, które w packu mają końce linii CRLF (arch 14.3).
    CRLF mają np. contributions w repozytorium generatora pobranym na Windowsie.
    Pliki są czytane bajtowo, bo tryb tekstowy zamienia CRLF na LF i ukryłby problem.
    """
    contributions = {pack_type: {file_name: content.replace("\n", "\r\n") for file_name, content in files.items()} for pack_type, files in CONTRIBUTIONS.items()}

    Step4(contribution_files_factory(contribution_packs, contributions), contribution_packs).write_composed_files()

    assert [file_name for file_name in FILES_WRITTEN_BY_STEP if b"\r" in (composed_staging_dir / file_name).read_bytes()] == []


def test_write_composed_files_allows_same_name_in_different_compose_sections(composed_staging_dir, contribution_packs_with_database, contribution_files_factory):
    """
    Sprawdza, czy ta sama nazwa w różnych sekcjach docker-compose.yml nie jest konfliktem, bo konflikt dotyczy tylko jednej sekcji.
    Usługa części database musi się nazywać database (arch 13.7.2), a autor packa Django z PostgreSQL naturalnie nazywa tak samo wolumen z danymi bazy.
    """
    compose = MINIMAL_BACKEND_COMPOSE + "    database:\n        image: postgres:18\n        volumes:\n            - database:/var/lib/postgresql/data\nvolumes:\n    database:\n"
    contributions = {**CONTRIBUTIONS, TemplatePackType.BACKEND_DB: {"docker-compose.yml": compose}}

    Step4(contribution_files_factory(contribution_packs_with_database, contributions), contribution_packs_with_database).write_composed_files()

    compose_data = read_compose(composed_staging_dir / "docker-compose.yml")
    assert list(compose_data["services"]) == ["frontend", "backend", "database"]
    assert compose_data["volumes"] == {"database": None}

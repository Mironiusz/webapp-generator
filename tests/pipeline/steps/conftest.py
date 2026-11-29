from __future__ import annotations

from collections.abc import Callable
from pathlib import Path

import pytest

from generator.common.schema import EnvName, EnvValue, Port, ProjectPart
from generator.planning.schema import SourceFiles


@pytest.fixture
def root_dir_name() -> str:
    """Zwraca nazwę katalogu generatora. Test może ją nadpisać przez parametrize, np. nazwą ze spacją."""
    return "generator"


@pytest.fixture
def root_dir(tmp_path: Path, root_dir_name: str) -> Path:
    """Tworzy katalog generatora, w którym leżą template packi i staging, tak jak w repozytorium generatora, i zwraca jego ścieżkę."""
    path = tmp_path / root_dir_name
    path.mkdir()
    return path


@pytest.fixture
def staging_dir(root_dir: Path, monkeypatch) -> Path:
    """
    Tworzy pusty katalog stagingu, jak po kroku 1, i zwraca jego ścieżkę.
    STAGING_DIR jest podmieniony w kroku 2, żeby test nie pisał do prawdziwego stagingu w TEMP.
    """
    path = root_dir / "TEMP" / "staging"
    path.mkdir(parents=True)
    monkeypatch.setattr("generator.pipeline.steps.step_2.STAGING_DIR", path)
    return path


@pytest.fixture
def template_dir_factory(root_dir: Path) -> Callable[[str], Path]:
    """Zwraca funkcję tworzącą w katalogu generatora pusty katalog template packa o podanej nazwie i zwracającą jego ścieżkę."""

    def create_template_dir(pack_name: str) -> Path:
        """Tworzy katalog template packa o podanej nazwie i zwraca jego ścieżkę."""
        template_dir = root_dir / "template_packs" / pack_name / "template"
        template_dir.mkdir(parents=True)
        return template_dir

    return create_template_dir


@pytest.fixture
def pack_file_factory() -> Callable[[Path, list[Path]], None]:
    """
    Zwraca funkcję tworzącą pliki w katalogu template packa pod ścieżkami względnymi od katalogu template, np. backend/app/main.py.
    Treścią pliku jest nazwa packa i ścieżka pliku, więc po kopii widać, z którego packa pochodzi plik.
    """

    def create_files(template_dir: Path, paths: list[Path]) -> None:
        """Tworzy pliki pod podanymi ścieżkami razem z brakującymi katalogami."""
        for path in paths:
            file_path = template_dir / path
            file_path.parent.mkdir(parents=True, exist_ok=True)
            file_path.write_text(f"{template_dir.parent.name}/{path.as_posix()}", encoding="utf-8")

    return create_files


@pytest.fixture
def full_files(template_dir_factory, pack_file_factory) -> dict[ProjectPart, SourceFiles]:
    """
    Zwraca pliki całościowe planu kombinacji bez bazy danych, jak Nuxt + FastAPI, z katalogami template obu packów jako źródłem, i tworzy te pliki na dysku.
    Pliki leżą w kilku poziomach podkatalogów i po kilka w jednym katalogu, tak jak w prawdziwym packu.
    """
    frontend_dir = template_dir_factory("test_frontend")
    backend_dir = template_dir_factory("test_backend")
    frontend_files = [Path(path) for path in ["frontend/README.md", "frontend/app/app.vue", "frontend/app/pages/index.vue", "frontend/public/favicon.ico"]]
    backend_files = [Path(path) for path in ["backend/.env.local.example", "backend/README.md", "backend/app/main.py", "backend/app/core/config.py", "backend/app/core/security.py"]]
    pack_file_factory(frontend_dir, frontend_files)
    pack_file_factory(backend_dir, backend_files)

    return {ProjectPart.FRONTEND: SourceFiles(source_dir=frontend_dir, files=frontend_files), ProjectPart.BACKEND: SourceFiles(source_dir=backend_dir, files=backend_files)}


@pytest.fixture
def env_staging_dir(staging_dir: Path, monkeypatch) -> Path:
    """
    Zwraca staging jak po kroku 2 kombinacji bez bazy danych, jak Nuxt + FastAPI, z katalogami frontendu i backendu.
    Katalog każdej części istnieje, bo krok 2 kopiuje do niego co najmniej README.md części (arch 13.2).
    STAGING_DIR jest podmieniony w kroku 3, żeby test nie pisał do prawdziwego stagingu w TEMP.
    """
    monkeypatch.setattr("generator.pipeline.steps.step_3.STAGING_DIR", staging_dir)
    for project_part in (ProjectPart.FRONTEND, ProjectPart.BACKEND):
        (staging_dir / project_part).mkdir()
    return staging_dir


@pytest.fixture
def database_env_staging_dir(env_staging_dir: Path) -> Path:
    """Zwraca staging jak po kroku 2 kombinacji z bazą danych, jak Nuxt + Django z PostgreSQL, w którym dochodzi katalog części database."""
    (env_staging_dir / ProjectPart.DATABASE).mkdir()
    return env_staging_dir


@pytest.fixture
def plan_ports() -> dict[ProjectPart, Port]:
    """Zwraca porty części z planu kombinacji bez bazy danych, inne niż domyślne z manifestów, jak po podaniu ich w konfiguracji."""
    return {ProjectPart.BACKEND: 8001, ProjectPart.FRONTEND: 3001}


@pytest.fixture
def plan_envs() -> dict[ProjectPart, dict[EnvName, EnvValue]]:
    """Zwraca sekrety części z planu kombinacji bez bazy danych: backend ma sekret jak FastAPI, a frontend pustą sekcję jak Nuxt (arch 10.7)."""
    return {ProjectPart.BACKEND: {"AUTH__SECRET_KEY": EnvValue("Zk3q-8vXo_2LmNfR9tWb4YcH7pJs1DgA5eKu0iQ6rTy")}, ProjectPart.FRONTEND: {}}


@pytest.fixture
def plan_ports_with_database(plan_ports: dict[ProjectPart, Port]) -> dict[ProjectPart, Port]:
    """Zwraca porty części z planu kombinacji z bazą danych, w której pack backend-db jest też właścicielem części database (arch 13.4)."""
    return {**plan_ports, ProjectPart.DATABASE: 5433}


@pytest.fixture
def plan_envs_with_database() -> dict[ProjectPart, dict[EnvName, EnvValue]]:
    """Zwraca sekrety części z planu kombinacji z bazą danych, w której hasło bazy wymagają backend i database, więc ma w obu tę samą wartość (arch 10.7)."""
    database_password = EnvValue("Pg7-hQ2_wLx9VbN4mK8sR1tZ6yC3dF5jA0eU_oIq")
    return {
        ProjectPart.BACKEND: {"DJANGO_SECRET_KEY": EnvValue("dJ4n-g0_S3cR3tKeY9vLm2XqW7bN5hT8pZ1cF6aU"), "POSTGRES_PASSWORD": database_password},
        ProjectPart.FRONTEND: {},
        ProjectPart.DATABASE: {"POSTGRES_PASSWORD": database_password},
    }

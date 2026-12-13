from __future__ import annotations

import json
import shutil
from collections.abc import Callable, Mapping
from pathlib import Path
from typing import Any

import pytest

from generator.common.schema import EnvName, EnvValue, Port, ProjectPart
from generator.planning.schema import SourceFiles
from generator.registry.schema import Manifest, TemplatePack, TemplatePackType
from generator.settings.config import METADATA_TEMP_DIR_NAME, STAGING_METADATA_FILE_NAME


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


@pytest.fixture
def composed_staging_dir(staging_dir: Path, monkeypatch) -> Path:
    """
    Zwraca staging, w którego roocie krok 4 zapisuje pliki składane i .gitignore.
    STAGING_DIR jest podmieniony w kroku 4, żeby test nie pisał do prawdziwego stagingu w TEMP.
    """
    monkeypatch.setattr("generator.pipeline.steps.step_4.STAGING_DIR", staging_dir)
    return staging_dir


@pytest.fixture
def contribution_pack_factory(root_dir: Path) -> Callable[[str, dict[str, Any]], TemplatePack]:
    """Zwraca funkcję tworzącą w katalogu generatora template pack z pustym katalogiem contributions i zwracającą jego TemplatePack, tak jak zwraca go rejestr."""

    def create_pack(pack_name: str, manifest_data: dict[str, Any]) -> TemplatePack:
        """Tworzy katalog contributions packa o podanej nazwie i zwraca TemplatePack z manifestem z podanych danych."""
        pack_dir = root_dir / "template_packs" / pack_name
        (pack_dir / "contributions").mkdir(parents=True)
        return TemplatePack(name=pack_name, path=pack_dir / "template", manifest=Manifest.model_validate(manifest_data))

    return create_pack


@pytest.fixture
def contribution_packs(contribution_pack_factory, frontend_manifest_data, backend_db_manifest_data) -> dict[TemplatePackType, TemplatePack]:
    """
    Zwraca template packi kombinacji bez bazy danych, jak Nuxt + FastAPI, z pustymi katalogami contributions.
    Pack backend-db nie deklaruje portu database, więc jest właścicielem tylko części backend.
    Nazwy packów nie zawierają nazw części, żeby nazwa części w komunikacie błędu nie pochodziła z nazwy packa.
    """
    backend_manifest_data = {key: value for key, value in backend_db_manifest_data.items() if key != "database"}
    backend_manifest_data |= {"ports": {"backend": 8000}, "required_envs": {"backend": ["AUTH__SECRET_KEY"]}}
    return {
        TemplatePackType.FRONTEND: contribution_pack_factory("test_nuxt", frontend_manifest_data),
        TemplatePackType.BACKEND_DB: contribution_pack_factory("test_fastapi", backend_manifest_data),
    }


@pytest.fixture
def contribution_packs_with_database(contribution_pack_factory, frontend_manifest_data, backend_db_manifest_data) -> dict[TemplatePackType, TemplatePack]:
    """Zwraca template packi kombinacji z bazą danych, jak Nuxt + Django z PostgreSQL, w której pack backend-db jest też właścicielem części database (arch 13.4)."""
    return {
        TemplatePackType.FRONTEND: contribution_pack_factory("test_nuxt", frontend_manifest_data),
        TemplatePackType.BACKEND_DB: contribution_pack_factory("test_django", backend_db_manifest_data),
    }


@pytest.fixture
def contribution_files_factory() -> Callable[..., dict[TemplatePackType, SourceFiles]]:
    """
    Zwraca funkcję zapisującą contributions w katalogach contributions template packów i zwracającą je jako pliki contributions planu generacji.
    Treść w str jest zapisywana w UTF-8 bez zamiany końców linii, a treść w bytes bajt w bajt, np. w innym kodowaniu albo z BOM.
    """

    def write_contributions(template_packs: Mapping[TemplatePackType, TemplatePack], contents: Mapping[TemplatePackType, Mapping[str, str | bytes]]) -> dict[TemplatePackType, SourceFiles]:
        """Zapisuje pliki contributions każdego packa i zwraca je razem z katalogiem contributions packa."""
        contribution_files = {}
        for pack_type, files in contents.items():
            contributions_dir = template_packs[pack_type].path.parent / "contributions"
            for file_name, content in files.items():
                (contributions_dir / file_name).write_bytes(content if isinstance(content, bytes) else content.encode("utf-8"))
            contribution_files[pack_type] = SourceFiles(source_dir=contributions_dir, files=[Path(file_name) for file_name in files])
        return contribution_files

    return write_contributions


@pytest.fixture
def project_staging_dir(staging_dir: Path, monkeypatch) -> Path:
    """
    Zwraca staging z gotowym projektem kombinacji bez bazy danych, jak Nuxt + FastAPI, jak po kroku 11.
    W roocie i w katalogach części leżą pliki ukryte, jak .env i .gitignore, a favicon.ico ma treść binarną ze wszystkimi bajtami.
    STAGING_DIR jest podmieniony w kroku 12, żeby test nie pisał do prawdziwego stagingu w TEMP.
    """
    monkeypatch.setattr("generator.pipeline.steps.step_12.STAGING_DIR", staging_dir)
    text_files = [
        "docker-compose.yml",
        "README.md",
        ".gitignore",
        ".env",
        ".env.example",
        "frontend/.env",
        "frontend/nuxt.config.ts",
        "frontend/app/app.vue",
        "frontend/public/robots.txt",
        "backend/.env",
        "backend/.env.local",
        "backend/app/main.py",
    ]
    for relative_path in text_files:
        file_path = staging_dir / relative_path
        file_path.parent.mkdir(parents=True, exist_ok=True)
        file_path.write_text(relative_path, encoding="utf-8")
    (staging_dir / "frontend/public/favicon.ico").write_bytes(bytes(range(256)))
    return staging_dir


@pytest.fixture
def project_temp_copy_dir(project_staging_dir: Path, output_dir: Path, monkeypatch) -> Path:
    """
    Tworzy w katalogu docelowym kopię tymczasową z gotowym projektem i zapisuje jej ścieżkę w stagingu, jak po kroku 12, i zwraca ścieżkę kopii.
    Kopia powstaje bez kroku 12, żeby błąd w kroku 12 nie psuł testów kroku 13, a jej nazwa ma format nazw losowanych w kroku 12.
    Ścieżka jest zapisana tak jak w kroku 12, czyli jako ścieżka absolutna pod kluczem METADATA_TEMP_DIR_NAME w JSON w UTF-8, a polskie znaki nie są escapowane.
    STAGING_DIR jest podmieniony w kroku 13, żeby test nie czytał z prawdziwego stagingu w TEMP.
    """
    monkeypatch.setattr("generator.pipeline.steps.step_13.STAGING_DIR", project_staging_dir)
    path = output_dir / "q8VtR2-xLmN_fW4bYcH7pJs1DgA5eKu0iQ6rTyZk3oE"
    shutil.copytree(project_staging_dir, path)
    (project_staging_dir / STAGING_METADATA_FILE_NAME).write_text(json.dumps({METADATA_TEMP_DIR_NAME: str(path)}, ensure_ascii=False), encoding="utf-8")
    return path


@pytest.fixture
def finalized_staging_dir(project_staging_dir: Path, project_temp_copy_dir: Path, monkeypatch) -> Path:
    """
    Zwraca staging jak po kroku 13: z gotowym projektem i plikiem z metadanymi runa, a zapisana w nim kopia tymczasowa ma już nazwę katalogu projektu.
    STAGING_DIR jest podmieniony w kroku 14, żeby test nie usunął prawdziwego stagingu w TEMP.
    """
    monkeypatch.setattr("generator.pipeline.steps.step_14.STAGING_DIR", project_staging_dir)
    project_temp_copy_dir.rename(project_temp_copy_dir.with_name("my_app"))
    return project_staging_dir

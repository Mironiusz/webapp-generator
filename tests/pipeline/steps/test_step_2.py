from pathlib import Path

import pytest

from generator.common.errors import GeneratorError
from generator.common.schema import ProjectPart
from generator.pipeline.steps.step_2 import Step2
from generator.planning.schema import SourceFiles
from tests.pipeline.steps.helpers import read_files

ENV_LOCAL_EXAMPLE = b"API__CORS_ORIGINS='[\"http://localhost:{{FRONTEND_PORT}}\"]'\n"


def test_copy_full_files_copies_plan_files_to_same_paths_in_staging(staging_dir, full_files):
    """
    Sprawdza, czy krok 2 kopiuje każdy plik całościowy z planu do stagingu pod tą samą ścieżką i z tą samą zawartością (arch 7.2, 13.2, 14.2).
    Ścieżka w template jest od razu ścieżką w projekcie, a na początku kroku staging jest pusty, więc żaden katalog części ani podkatalog jeszcze w nim nie istnieje.
    """
    Step2(full_files).copy_full_files()

    assert read_files(staging_dir) == read_files(full_files[ProjectPart.FRONTEND].source_dir) | read_files(full_files[ProjectPart.BACKEND].source_dir)


def test_copy_full_files_copies_only_plan_files(staging_dir, full_files, pack_file_factory):
    """
    Sprawdza, czy krok 2 kopiuje tylko pliki z planu, a nie całe katalogi części, bo śmieci z lokalnego uruchamiania packa nie mogą trafić do projektu (arch 11.4, 14.2).
    Na dysku packów leżą pliki spoza planu: venv, lokalny .env, deweloperski docker-compose.yml części (arch 13.2) i node_modules.
    """
    pack_file_factory(full_files[ProjectPart.BACKEND].source_dir, [Path("backend/.venv/pyvenv.cfg"), Path("backend/.env"), Path("backend/docker-compose.yml")])
    pack_file_factory(full_files[ProjectPart.FRONTEND].source_dir, [Path("frontend/node_modules/nuxt/package.json")])

    Step2(full_files).copy_full_files()

    assert set(read_files(staging_dir)) == {path.as_posix() for source_files in full_files.values() for path in source_files.files}


def test_copy_full_files_keeps_port_tokens_in_env_local_example(staging_dir, full_files):
    """
    Sprawdza, czy krok 2 kopiuje .env.local.example z tokenami portów bez zmian (arch 14.4, 14.5.1, 14.5.5).
    Renderer nie podstawia w template'ach żadnych wartości, a tokeny podmienia dopiero krok 3.
    """
    (full_files[ProjectPart.BACKEND].source_dir / "backend/.env.local.example").write_bytes(ENV_LOCAL_EXAMPLE)

    Step2(full_files).copy_full_files()

    assert (staging_dir / "backend/.env.local.example").read_bytes() == ENV_LOCAL_EXAMPLE


def test_copy_full_files_copies_database_files_from_their_source_dir(staging_dir, full_files, pack_file_factory):
    """
    Sprawdza, czy krok 2 kopiuje też pliki części database z jej katalogu źródłowego z planu (arch 7.5, 11.2, 13.4).
    Katalogiem źródłowym jest katalog template packa backend-db, jak w kombinacji z Django i PostgreSQL.
    """
    backend_dir = full_files[ProjectPart.BACKEND].source_dir
    database_files = [Path("database/README.md"), Path("database/init/01_extensions.sql")]
    pack_file_factory(backend_dir, database_files)

    Step2({**full_files, ProjectPart.DATABASE: SourceFiles(source_dir=backend_dir, files=database_files)}).copy_full_files()

    assert read_files(staging_dir) == read_files(full_files[ProjectPart.FRONTEND].source_dir) | read_files(backend_dir)


@pytest.mark.usefixtures("staging_dir")
def test_copy_full_files_raises_generator_error_with_path_of_missing_file(full_files):
    """
    Sprawdza, czy plik z planu, którego nie ma już na dysku, kończy krok 2 błędem GeneratorError ze ścieżką tego pliku, a nie surowym błędem systemu plików (arch 6.10, 7.4).
    Plik znika np. wtedy, gdy autor packa usunie go w trakcie generacji, już po utworzeniu planu.
    """
    missing_file = full_files[ProjectPart.BACKEND].source_dir / "backend/app/main.py"
    missing_file.unlink()

    with pytest.raises(GeneratorError) as pr:
        Step2(full_files).copy_full_files()

    assert str(missing_file) in str(pr.value)


def test_copy_full_files_copies_binary_file_byte_for_byte(staging_dir, full_files):
    """
    Sprawdza, czy plik binarny, np. favicon.ico z katalogu public packa Nuxta, trafia do stagingu bajt w bajt.
    Treść ma wszystkie możliwe bajty, w tym bajt zerowy i końce linii, które zepsułaby kopia w trybie tekstowym.
    """
    favicon = bytes(range(256))
    (full_files[ProjectPart.FRONTEND].source_dir / "frontend/public/favicon.ico").write_bytes(favicon)

    Step2(full_files).copy_full_files()

    assert (staging_dir / "frontend/public/favicon.ico").read_bytes() == favicon


@pytest.mark.parametrize("root_dir_name", [pytest.param("Jan Kowalski", id="space"), pytest.param("Michał Żółkowski", id="polish_letters")])
def test_copy_full_files_copies_plan_files_when_generator_path_has_space_or_polish_letters(staging_dir, full_files):
    """
    Sprawdza, czy krok 2 kopiuje pliki, gdy generator leży w ścieżce ze spacją albo polskimi znakami, np. w katalogu domowym użytkownika na Windowsie, więc mają je ścieżki packów i stagingu.
    Parametryzacja nadpisuje fixture root_dir_name: spacja w nazwie katalogu, polskie znaki, które psują ścieżkę odczytaną w innym kodowaniu niż UTF-8.
    """
    Step2(full_files).copy_full_files()

    assert read_files(staging_dir) == read_files(full_files[ProjectPart.FRONTEND].source_dir) | read_files(full_files[ProjectPart.BACKEND].source_dir)

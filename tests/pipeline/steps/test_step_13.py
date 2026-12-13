import sys

import pytest

from generator.common.errors import GeneratorError
from generator.pipeline.steps.step_13 import Step13
from tests.pipeline.steps.helpers import read_files

PROJECT_NAME = "my_app"

WINDOWS_ONLY_OPEN_FILE_BLOCKS_RENAME = pytest.mark.skipif(sys.platform != "win32", reason="Only Windows blocks renaming a directory with a file opened by another program")


def test_rename_to_project_dir_moves_temp_copy_to_project_dir(project_temp_copy_dir, output_dir):
    """
    Sprawdza, czy krok 13 zamienia kopię tymczasową na katalog projektu z tymi samymi ścieżkami i zawartością plików (arch 7.2, 9.4).
    Po kroku kopii tymczasowej już nie ma, więc cleanup po błędzie w kroku 14 nie rusza katalogu projektu (arch 6.9).
    """
    project_files = read_files(project_temp_copy_dir)

    Step13(output_dir / PROJECT_NAME).rename_to_project_dir()

    assert list(output_dir.iterdir()) == [output_dir / PROJECT_NAME]
    assert read_files(output_dir / PROJECT_NAME) == project_files


@pytest.mark.usefixtures("project_temp_copy_dir")
def test_rename_to_project_dir_keeps_other_content_of_output_dir(output_dir):
    """
    Sprawdza, czy krok 13 nie zmienia pozostałej zawartości katalogu docelowego, bo katalog docelowy nie musi być pusty, a usuwanie obejmuje tylko katalog projektu (arch 2.17, 10.3).
    W katalogu docelowym leży inny projekt i luźny plik.
    """
    other_files = {"other_app/README.md": b"Other project", "notes.txt": b"Notes"}
    for relative_path, content in other_files.items():
        file_path = output_dir / relative_path
        file_path.parent.mkdir(exist_ok=True)
        file_path.write_bytes(content)

    Step13(output_dir / PROJECT_NAME).rename_to_project_dir()

    assert {path: content for path, content in read_files(output_dir).items() if path in other_files} == other_files


@pytest.mark.parametrize("old_project_files", [pytest.param([], id="empty"), pytest.param(["README.md", ".env", "backend/app/old_module.py"], id="previous_project")])
def test_rename_to_project_dir_replaces_existing_project_dir_with_temp_copy(project_temp_copy_dir, output_dir, old_project_files):
    """
    Sprawdza, czy istniejący katalog projektu zostaje zastąpiony kopią tymczasową, a w katalogu projektu jest wyłącznie nowy projekt (arch 2.18, 9.4, 10.3).
    Pusty katalog projektu przechodzi walidację bez potwierdzenia, np. gdy użytkownik utworzył go wcześniej ręcznie, a katalog z poprzednią wersją projektu po potwierdzeniu w kreatorze albo z flagą --force.
    Poprzednia wersja ma pliki o tych samych ścieżkach co nowy projekt, ale z inną zawartością, i plik, którego w nowym projekcie nie ma.
    """
    project_dir = output_dir / PROJECT_NAME
    project_dir.mkdir()
    for relative_path in old_project_files:
        file_path = project_dir / relative_path
        file_path.parent.mkdir(parents=True, exist_ok=True)
        file_path.write_text("Previous version", encoding="utf-8")
    project_files = read_files(project_temp_copy_dir)

    Step13(project_dir).rename_to_project_dir()

    assert read_files(project_dir) == project_files


@pytest.mark.skipif(sys.platform != "win32", reason="Only Windows blocks removing a directory that is the working directory of a process")
@pytest.mark.usefixtures("project_temp_copy_dir")
def test_rename_to_project_dir_raises_generator_error_with_project_dir_path_when_project_dir_is_in_use(output_dir, monkeypatch):
    """
    Sprawdza, czy istniejący katalog projektu, którego nie da się usunąć, bo jest katalogiem roboczym innego programu, np. terminala otwartego w pustym katalogu projektu, kończy krok 13 błędem GeneratorError ze ścieżką katalogu projektu, a nie surowym błędem systemu plików (arch 6.10, 7.4).
    Katalogiem roboczym jest tu proces testów, bo Windows blokuje usunięcie katalogu roboczego tak samo dla każdego procesu.
    """
    project_dir = output_dir / PROJECT_NAME
    project_dir.mkdir()
    monkeypatch.chdir(project_dir)

    with pytest.raises(GeneratorError) as pr:
        Step13(project_dir).rename_to_project_dir()

    assert str(project_dir) in str(pr.value)


@WINDOWS_ONLY_OPEN_FILE_BLOCKS_RENAME
def test_rename_to_project_dir_raises_generator_error_with_paths_when_file_in_temp_copy_is_open(project_temp_copy_dir, output_dir):
    """Sprawdza, czy plik w kopii tymczasowej otwarty przez inny program, np. antywirus skanujący świeżo skopiowane pliki, kończy krok 13 błędem GeneratorError ze ścieżkami kopii i katalogu projektu, a nie surowym błędem systemu plików (arch 6.10, 7.4)."""
    project_dir = output_dir / PROJECT_NAME

    with (project_temp_copy_dir / "README.md").open("rb"), pytest.raises(GeneratorError) as pr:
        Step13(project_dir).rename_to_project_dir()

    assert str(project_temp_copy_dir) in str(pr.value)
    assert str(project_dir) in str(pr.value)


@WINDOWS_ONLY_OPEN_FILE_BLOCKS_RENAME
def test_rename_to_project_dir_leaves_no_project_in_project_dir_when_rename_fails(project_temp_copy_dir, output_dir):
    """
    Sprawdza, czy nieudana zmiana nazwy nie zostawia w katalogu projektu ani części projektu, ani całego, bo zmiana nazwy w obrębie jednego dysku jest atomowa, a nieudana generacja nie może zostawić wyniku w katalogu projektu (arch 9.4, KA-IDEMP-02).
    Zmiana nazwy nie udaje się przez plik w kopii otwarty przez inny program, np. antywirus. Przeniesienie, które po nieudanej zmianie nazwy kopiuje pliki, zostawiłoby projekt w katalogu projektu.
    """
    project_dir = output_dir / PROJECT_NAME

    with (project_temp_copy_dir / "README.md").open("rb"), pytest.raises(GeneratorError):
        Step13(project_dir).rename_to_project_dir()

    assert not project_dir.exists()


@pytest.mark.parametrize("output_dir_name", [pytest.param("Jan Kowalski", id="space"), pytest.param("Michał Żółkowski", id="polish_letters")])
def test_rename_to_project_dir_moves_temp_copy_when_output_dir_has_space_or_polish_letters(project_temp_copy_dir, output_dir):
    """
    Sprawdza, czy krok 13 znajduje kopię tymczasową po ścieżce zapisanej w stagingu, gdy katalog docelowy leży w ścieżce ze spacją albo polskimi znakami, np. w katalogu domowym użytkownika na Windowsie.
    Parametryzacja nadpisuje fixture output_dir_name: spacja w nazwie katalogu, polskie znaki, które psują ścieżkę odczytaną w innym kodowaniu niż UTF-8.
    """
    project_files = read_files(project_temp_copy_dir)

    Step13(output_dir / PROJECT_NAME).rename_to_project_dir()

    assert read_files(output_dir / PROJECT_NAME) == project_files

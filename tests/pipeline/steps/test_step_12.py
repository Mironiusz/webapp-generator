import pytest

from generator.common.errors import GeneratorError
from generator.common.metadata import read_temp_dir
from generator.pipeline.steps.step_12 import Step12
from generator.settings.config import STAGING_METADATA_FILE_NAME
from tests.pipeline.steps.helpers import read_files

PROJECT_NAME = "my_app"


def test_copy_project_to_temp_records_temp_dir_path_in_staging(project_staging_dir, output_dir):
    """Sprawdza, czy po kroku 12 w stagingu jest zapisana ścieżka katalogu tymczasowego, który krok utworzył w katalogu docelowym, bo z niej korzysta cleanup (arch 7.2, 8.2, 8.4)."""
    Step12(output_dir / PROJECT_NAME).copy_project_to_temp()

    assert list(output_dir.iterdir()) == [read_temp_dir(project_staging_dir)]


def test_copy_project_to_temp_copies_project_to_temp_dir_instead_of_project_dir(project_staging_dir, output_dir):
    """
    Sprawdza, czy krok 12 kopiuje projekt ze stagingu do katalogu tymczasowego w katalogu docelowym pod tymi samymi ścieżkami i z tą samą zawartością, a katalogu projektu jeszcze nie tworzy (arch 9.4, KA-IDEMP-02).
    Do kopii nie trafia plik z metadanymi runa, bo katalog projektu zawiera wyłącznie wygenerowany projekt (arch 2.18).
    """
    project_files = read_files(project_staging_dir)

    Step12(output_dir / PROJECT_NAME).copy_project_to_temp()

    assert not (output_dir / PROJECT_NAME).exists()
    assert [read_files(temp_dir) for temp_dir in output_dir.iterdir()] == [project_files]


@pytest.mark.usefixtures("project_staging_dir")
def test_copy_project_to_temp_keeps_other_content_of_output_dir(output_dir):
    """
    Sprawdza, czy krok 12 nie zmienia pozostałej zawartości katalogu docelowego, bo katalog docelowy nie musi być pusty (arch 2.17, spec 5).
    W katalogu docelowym leży inny projekt, luźny plik i poprzednia wersja generowanego projektu, której zawartość jest usuwana dopiero tuż przed zmianą nazwy w kroku 13 (arch 9.4).
    """
    for relative_path in ["other_app/README.md", "notes.txt", f"{PROJECT_NAME}/README.md"]:
        file_path = output_dir / relative_path
        file_path.parent.mkdir(exist_ok=True)
        file_path.write_text(relative_path, encoding="utf-8")
    existing_files = read_files(output_dir)

    Step12(output_dir / PROJECT_NAME).copy_project_to_temp()

    assert {path: content for path, content in read_files(output_dir).items() if path in existing_files} == existing_files


def test_copy_project_to_temp_records_temp_dir_path_before_copying(project_staging_dir, output_dir, monkeypatch):
    """
    Sprawdza, czy ścieżka katalogu tymczasowego jest zapisana w stagingu, zanim zacznie się kopia, żeby cleanup usunął częściową kopię także po przerwaniu albo zabiciu procesu w trakcie kopii (arch 8.4).
    Ctrl+c jest udawany w metodzie kopiującej staging, bo tylko tam da się go wywołać w przewidywalnym momencie.
    """

    def interrupt(*_args, **_kwargs) -> None:
        raise KeyboardInterrupt

    monkeypatch.setattr(Step12, "_copy_staging", interrupt)

    with pytest.raises(KeyboardInterrupt):
        Step12(output_dir / PROJECT_NAME).copy_project_to_temp()

    temp_dir = read_temp_dir(project_staging_dir)
    assert temp_dir is not None
    assert temp_dir.parent == output_dir


@pytest.mark.usefixtures("project_staging_dir")
def test_copy_project_to_temp_raises_generator_error_with_output_dir_path_when_output_dir_is_missing(output_dir):
    """
    Sprawdza, czy brak katalogu docelowego kończy krok 12 błędem GeneratorError ze ścieżką katalogu docelowego, a nie surowym błędem systemu plików (arch 6.10, 7.4).
    Katalog docelowy znika np. wtedy, gdy leży na dysku zewnętrznym albo sieciowym odłączonym w trakcie weryfikacji, już po walidacji konfiguracji.
    """
    output_dir.rmdir()

    with pytest.raises(GeneratorError) as pr:
        Step12(output_dir / PROJECT_NAME).copy_project_to_temp()

    assert str(output_dir) in str(pr.value)


def test_copy_project_to_temp_copies_file_named_like_metadata_file_from_subdirectory(project_staging_dir, output_dir):
    """
    Sprawdza, czy plik projektu o tej samej nazwie co plik z metadanymi runa, ale w podkatalogu, trafia do kopii, bo krok pomija tylko plik z metadanymi w roocie stagingu.
    Taki plik ma np. frontend, który trzyma w katalogu public plik z wersją aplikacji sprawdzany przez przeglądarkę.
    """
    (project_staging_dir / "frontend/public" / STAGING_METADATA_FILE_NAME).write_text('{"version": "1.0.0"}', encoding="utf-8")
    project_files = read_files(project_staging_dir)

    Step12(output_dir / PROJECT_NAME).copy_project_to_temp()

    assert [read_files(temp_dir) for temp_dir in output_dir.iterdir()] == [project_files]


@pytest.mark.parametrize("output_dir_name", [pytest.param("Jan Kowalski", id="space"), pytest.param("Michał Żółkowski", id="polish_letters")])
def test_copy_project_to_temp_records_temp_dir_path_when_output_dir_has_space_or_polish_letters(project_staging_dir, output_dir):
    """
    Sprawdza, czy krok 12 zapisuje ścieżkę katalogu tymczasowego, gdy katalog docelowy leży w ścieżce ze spacją albo polskimi znakami, np. w katalogu domowym użytkownika na Windowsie.
    Parametryzacja nadpisuje fixture output_dir_name: spacja w nazwie katalogu, polskie znaki, które psują ścieżkę zapisaną albo odczytaną w innym kodowaniu niż UTF-8.
    """
    Step12(output_dir / PROJECT_NAME).copy_project_to_temp()

    assert list(output_dir.iterdir()) == [read_temp_dir(project_staging_dir)]

import sys

import pytest

from generator.common.errors import CleanupError
from generator.output.cleanup import Cleanup


def test_run_cleanup_succeeds_when_staging_dir_does_not_exist(tmp_path):
    """Sprawdza, czy cleanup kończy się bez błędu, gdy stagingu nie ma, czyli przy pierwszym runie i po udanym runie, bo krok 1 uruchamia cleanup na początku każdego runa (arch 8.2, 8.4)."""
    Cleanup(tmp_path / "staging").run_cleanup()


def test_run_cleanup_removes_staging_dir(staging_dir):
    """Sprawdza, czy po błędzie przed krokiem 12, czyli bez zapisanej ścieżki kopii tymczasowej, cleanup usuwa katalog stagingu razem z plikami i podkatalogami projektu (arch 8.1, 8.2, 9.1)."""
    Cleanup(staging_dir).run_cleanup()

    assert not staging_dir.exists()


def test_run_cleanup_removes_temp_copy_recorded_in_staging(staging_dir, temp_copy_dir):
    """Sprawdza, czy cleanup usuwa z katalogu docelowego częściową kopię tymczasową, której ścieżka jest zapisana w stagingu, czyli po błędzie albo przerwaniu w kroku 12 (arch 8.1, 8.2, 8.4)."""
    Cleanup(staging_dir).run_cleanup()

    assert not temp_copy_dir.exists()


def test_run_cleanup_keeps_project_dir_when_recorded_temp_copy_was_renamed(staging_dir, temp_copy_dir):
    """Sprawdza, czy po udanym kroku 13, czyli po zmianie nazwy kopii tymczasowej na katalog projektu, cleanup kończy się bez błędu i nie rusza katalogu projektu (arch 6.9, 8.2)."""
    project_dir = temp_copy_dir.rename(temp_copy_dir.with_name("my_app"))
    project_files = sorted(project_dir.rglob("*"))

    Cleanup(staging_dir).run_cleanup()

    assert sorted(project_dir.rglob("*")) == project_files


@pytest.mark.usefixtures("temp_copy_dir")
def test_run_cleanup_keeps_existing_project_dir_when_removing_temp_copy(staging_dir, output_dir):
    """
    Sprawdza, czy przy ponownej generacji do istniejącego katalogu projektu cleanup usuwa tylko kopię tymczasową, a poprzedni projekt zostaje nietknięty (arch 1.3, 9.4, KA-IDEMP-01).
    Zawartość istniejącego katalogu projektu jest usuwana dopiero tuż przed zmianą nazwy, więc błąd w trakcie kopii nie może jej ruszyć.
    """
    project_dir = output_dir / "my_app"
    project_dir.mkdir()
    (project_dir / "README.md").write_text("Previous version", encoding="utf-8")
    project_files = sorted(project_dir.rglob("*"))

    Cleanup(staging_dir).run_cleanup()

    assert sorted(project_dir.rglob("*")) == project_files


def test_run_cleanup_passes_interruption_without_changing_it(staging_dir, monkeypatch):
    """
    Sprawdza, czy ctrl+c w trakcie cleanupu wychodzi z niego jako KeyboardInterrupt, a nie CleanupError, bo przerwania cleanupu nie blokuję (arch 8.4).
    Ctrl+c jest udawany w trakcie usuwania stagingu, bo tylko tam da się go wywołać w przewidywalnym momencie.
    Przerwanie pada w shutil.rmtree wołanym przez wspólne remove_dir, więc test sprawdza, że ani remove_dir, ani Cleanup nie zamieniają go na błąd.
    """

    def interrupt(*_args, **_kwargs) -> None:
        raise KeyboardInterrupt

    monkeypatch.setattr("generator.common.files.shutil.rmtree", interrupt)

    with pytest.raises(KeyboardInterrupt):
        Cleanup(staging_dir).run_cleanup()


@pytest.mark.parametrize("output_dir_name", [pytest.param("Jan Kowalski", id="space"), pytest.param("Michał Żółkowski", id="polish_letters")])
def test_run_cleanup_removes_temp_copy_from_path_with_space_or_polish_letters(staging_dir, temp_copy_dir):
    """
    Sprawdza, czy cleanup usuwa kopię tymczasową, gdy katalog docelowy leży w ścieżce ze spacją albo polskimi znakami, np. w katalogu domowym użytkownika na Windowsie.
    Parametryzacja nadpisuje fixture output_dir_name: spacja w nazwie katalogu, polskie znaki, które psują ścieżkę odczytaną w innym kodowaniu niż UTF-8.
    """
    Cleanup(staging_dir).run_cleanup()

    assert not temp_copy_dir.exists()


@pytest.mark.skipif(sys.platform != "win32", reason="Only Windows blocks removing a file opened by another program")
def test_run_cleanup_raises_cleanup_error_with_staging_path_when_file_in_staging_is_open(staging_dir):
    """Sprawdza, czy plik w stagingu otwarty przez inny program, np. log trzymany przez proces albo antywirus, kończy cleanup błędem CleanupError ze ścieżką stagingu, a nie surowym błędem systemu plików (arch 6.10, 7.4)."""
    with (staging_dir / "backend.log").open("w", encoding="utf-8"), pytest.raises(CleanupError) as pr:
        Cleanup(staging_dir).run_cleanup()

    assert str(staging_dir) in str(pr.value)

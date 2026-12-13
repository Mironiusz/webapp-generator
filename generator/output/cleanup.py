from pathlib import Path

from generator.common.compose import remove_compose_project
from generator.common.errors import CleanupError, GeneratorError
from generator.common.files import remove_dir
from generator.common.metadata import read_temp_dir
from generator.settings.config import COMPOSE_FILE_NAME
from generator.settings.logger import get_logger

logger = get_logger(__name__)


class Cleanup:
    """
    Zarządza cleanupem runa.
    Cleanup, w tej kolejności:

    - zatrzymuje i usuwa kontenery, sieci i wolumeny projektu Docker Compose stagingu oraz obrazy zbudowane dla tego projektu
    - usuwa kopię tymczasową z katalogu docelowego, jeśli jej ścieżka jest zapisana w stagingu, a kopia nadal istnieje
    - usuwa katalog stagingu

    Cleanup jest uruchamiany przez core po błędzie lub przerwaniu generacji, a przez krok 1 na początku każdego runa.
    """

    def __init__(self, staging_dir: Path):
        self.staging_dir = staging_dir
        self.compose_path = self.staging_dir / COMPOSE_FILE_NAME

    def _get_last_temp_dir(self) -> Path | None:
        """
        Zwraca zapisaną w stagingu ścieżkę katalogu kopii tymczasowej albo None, gdy w stagingu nie ma pliku z metadanymi runa.
        Błąd odczytu i niepoprawny plik z metadanymi zgłasza jako CleanupError ze ścieżką pliku.
        """
        try:
            return read_temp_dir(self.staging_dir)
        except GeneratorError as e:
            raise CleanupError(str(e)) from e

    def _stop_containers(self) -> None:
        """
        Zatrzymuje i usuwa kontenery, sieci i wolumeny projektu Docker Compose stagingu oraz obrazy zbudowane dla tego projektu.
        Jeśli w stagingu nie ma docker-compose.yml, nic nie robi, bo zasoby Dockera powstają dopiero po złożeniu tego pliku w kroku 4.
        Błąd Docker Compose zgłasza jako CleanupError z przyczyną.
        """
        if not self.compose_path.is_file():
            return

        try:
            remove_compose_project(self.staging_dir)
        except GeneratorError as e:
            raise CleanupError(str(e)) from e

    def _remove_dir(self, target_dir: Path) -> None:
        """
        Usuwa podany katalog albo nic nie robi, jeśli nie istnieje.
        Błąd systemu plików, np. plik zablokowany przez inny program, zgłasza jako CleanupError ze ścieżką katalogu.
        """
        try:
            remove_dir(target_dir)
        except GeneratorError as e:
            raise CleanupError(str(e)) from e

    def run_cleanup(self) -> None:
        """
        Wykonuje cleanup runa.
        Błędy narzędzi zgłasza jako CleanupError, a przerwania przez użytkownika nie łapie, bo core i krok 1 potrzebują po nich innego zachowania.
        """
        temp_dir = self._get_last_temp_dir()
        self._stop_containers()
        if temp_dir is not None:
            self._remove_dir(temp_dir)
        self._remove_dir(self.staging_dir)

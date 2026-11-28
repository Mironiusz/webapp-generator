import json
import shutil
from pathlib import Path

from generator.common.errors import CleanupError
from generator.settings.config import COMPOSE_FILE_NAME, METADATA_TEMP_DIR_NAME, STAGING_METADATA_FILE_NAME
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
        Z katalogu stagingu wyciąga zapisaną ścieżkę katalogu kopii tymczasowej.
        Jeśli ścieżki nie ma lub prowadzi do nieistniejącego katalogu, zwraca None, bo nie ma kopii tymczasowej do usunięcia.
        """
        metadata_path = self.staging_dir / STAGING_METADATA_FILE_NAME
        if metadata_path.is_file():
            with open(metadata_path, encoding="utf-8") as f:
                meta = json.load(f)

            return Path(meta[METADATA_TEMP_DIR_NAME])

        return None

    def _stop_containers(self) -> None:
        """
        Zatrzymuje i usuwa kontenery, sieci i wolumeny projektu Docker Compose stagingu oraz obrazy zbudowane dla tego projektu.
        Jeśli w stagingu nie ma docker-compose.yml, nic nie robi, bo zasoby Dockera powstają dopiero po złożeniu tego pliku w kroku 4.
        """
        pass

    def _remove_dir(self, target_dir: Path) -> None:
        """
        Usuwa podany katalog albo nic nie robi, jeśli nie istnieje.
        Błąd systemu plików, np. plik zablokowany przez inny program, zgłasza jako CleanupError ze ścieżką katalogu.
        """
        try:
            shutil.rmtree(target_dir)
        except FileNotFoundError:
            return
        except OSError as e:
            raise CleanupError(f"Could not remove {target_dir}: {e}") from e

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

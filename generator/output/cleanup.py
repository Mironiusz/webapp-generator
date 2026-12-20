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
    Sprząta po runie: zasoby Dockera, kopię tymczasową i staging.
    Uruchamia go core po błędzie albo przerwaniu i krok 1 na początku każdego runa.
    """

    def __init__(self, staging_dir: Path):
        self.staging_dir = staging_dir
        self.compose_path = self.staging_dir / COMPOSE_FILE_NAME

    def _get_last_temp_dir(self) -> Path | None:
        """Zwraca zapisaną w stagingu ścieżkę kopii tymczasowej albo None."""
        try:
            return read_temp_dir(self.staging_dir)
        except GeneratorError as e:
            raise CleanupError(str(e)) from e

    def _stop_containers(self) -> None:
        """
        Usuwa zasoby Dockera projektu ze stagingu.
        Bez docker-compose.yml nic nie robi, bo przed krokiem 4 nie ma jeszcze czego usuwać.
        """
        if not self.compose_path.is_file():
            return

        try:
            remove_compose_project(self.staging_dir)
        except GeneratorError as e:
            raise CleanupError(str(e)) from e

    def _remove_dir(self, target_dir: Path) -> None:
        """Usuwa katalog, a błąd zamienia na CleanupError."""
        try:
            remove_dir(target_dir)
        except GeneratorError as e:
            raise CleanupError(str(e)) from e

    def run_cleanup(self) -> None:
        """
        Wykonuje cleanup runa.
        Staging usuwa na końcu, bo trzyma ścieżkę kopii tymczasowej i docker-compose.yml.
        """
        temp_dir = self._get_last_temp_dir()
        self._stop_containers()
        if temp_dir is not None:
            self._remove_dir(temp_dir)
        self._remove_dir(self.staging_dir)

from pathlib import Path

from generator.common.errors import GeneratorError
from generator.output.cleanup import Cleanup
from generator.settings.config import STAGING_DIR
from generator.settings.logger import get_logger

logger = get_logger(__name__)


class Step1:
    """Zarządza wykonaniem kroku 1: cleanup pozostałości poprzedniego runa i utworzenie pustego katalogu stagingu."""

    def _create_staging_dir(self, target_dir: Path) -> None:
        """
        Tworzy katalog stagingu.
        Istniejący katalog oznacza, że cleanup go nie usunął, więc kończy się błędem.
        """
        try:
            target_dir.mkdir()
        except FileExistsError as e:
            raise GeneratorError(f"Cleanup did not remove the staging directory {target_dir}") from e
        except FileNotFoundError as e:
            raise GeneratorError(f"Could not create the staging directory {target_dir}, because its parent directory {target_dir.parent} does not exist") from e

    def prepare_staging(self) -> None:
        """
        Uruchamia cleanup i tworzy pusty katalog stagingu.
        Cleanup jest tu potrzebny, bo zabity proces nie sprząta po sobie.
        """
        Cleanup(STAGING_DIR).run_cleanup()
        self._create_staging_dir(STAGING_DIR)

        logger.info("Cleaned up previous run and created empty staging directory")

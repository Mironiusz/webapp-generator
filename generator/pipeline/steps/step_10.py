from generator.common.make import run_make
from generator.common.schema import ProjectPart
from generator.settings.config import STAGING_DIR
from generator.settings.logger import get_logger

logger = get_logger(__name__)


class Step10:
    """Krok 10: testy integracyjne i test happy path."""

    def run_integration_and_happy_path_tests(self) -> None:
        """
        Uruchamia testy integracyjne, a potem test happy path.
        Oba dostarcza frontend, więc są takie same dla każdego backendu.
        """
        run_make(STAGING_DIR, ProjectPart.FRONTEND, "test-integration")
        run_make(STAGING_DIR, ProjectPart.FRONTEND, "happy-path")
        logger.info("Integration and happy path tests passed")

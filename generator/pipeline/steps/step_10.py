from generator.common.make import run_make
from generator.common.schema import ProjectPart
from generator.settings.config import STAGING_DIR
from generator.settings.logger import get_logger

logger = get_logger(__name__)


class Step10:
    """Zarządza wykonaniem kroku 10: uruchomienie testów integracyjnych frontend-backend i testu happy path."""

    def run_integration_and_happy_path_tests(self) -> None:
        """
        Uruchamia na działającym projekcie stagingu testy integracyjne frontend-backend, a potem test happy path.
        Oba dostarcza frontend, więc są takie same dla każdego backendu.
        Nieudane testy i brak make zgłasza jako GeneratorError z przyczyną.
        """
        run_make(STAGING_DIR, ProjectPart.FRONTEND, "test-integration")
        run_make(STAGING_DIR, ProjectPart.FRONTEND, "happy-path")
        logger.info("Integration and happy path tests passed")

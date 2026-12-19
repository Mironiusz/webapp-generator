from generator.common.commands import run_command
from generator.common.schema import ProjectPart
from generator.settings.config import STAGING_COMPOSE_PROJECT_NAME, STAGING_DIR
from generator.settings.logger import get_logger

logger = get_logger(__name__)


class Step9:
    """Zarządza wykonaniem kroku 9: uruchomienie testów frontendu i backendu."""

    def _run_part_tests(self, project_part: ProjectPart) -> None:
        """
        Uruchamia przez make test testy podanej części projektu w stagingu.
        Przekazuje do make nazwę projektu Docker Compose stagingu, bo bez niej testy zostawiłyby zasoby Dockera, których cleanup nie usuwa.
        Nieudane testy i brak make zgłasza jako GeneratorError z przyczyną.
        """
        run_command(["make", "-C", str(STAGING_DIR / project_part), "test", f"COMPOSE_PROJECT_NAME={STAGING_COMPOSE_PROJECT_NAME}"])

    def run_project_tests(self) -> None:
        """
        Uruchamia testy frontendu, a potem backendu.
        Pomija część database, bo makefile z testami mają tylko frontend i backend.
        """
        self._run_part_tests(ProjectPart.FRONTEND)
        self._run_part_tests(ProjectPart.BACKEND)
        logger.info("Frontend and backend tests passed")

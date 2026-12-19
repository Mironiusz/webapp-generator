from pathlib import Path

from generator.common.commands import run_command
from generator.common.schema import ProjectPart
from generator.settings.config import STAGING_COMPOSE_PROJECT_NAME
from generator.settings.logger import get_logger

logger = get_logger(__name__)


def run_make(staging_dir: Path, project_part: ProjectPart, target: str) -> None:
    """
    Uruchamia przez make podany target z makefile części projektu w stagingu.
    Przekazuje do make nazwę projektu Docker Compose stagingu, bo bez niej testy nie widziałyby działających usług i zostawiłyby zasoby Dockera, których cleanup nie usuwa.
    Komendę i stdout udanego wywołania loguje na poziomie debug, a wyjście nieudanego loguje run_command.
    Błędy zgłasza tak jak run_command.
    """
    command = ["make", "-C", str(staging_dir / project_part), target, f"COMPOSE_PROJECT_NAME={STAGING_COMPOSE_PROJECT_NAME}"]
    logger.debug("Running %s", " ".join(command))
    output = run_command(command)
    logger.debug("Make output: %s", output.strip())

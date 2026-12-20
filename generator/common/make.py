from pathlib import Path

from generator.common.commands import run_command
from generator.common.schema import ProjectPart
from generator.settings.config import STAGING_COMPOSE_PROJECT_NAME
from generator.settings.logger import get_logger

logger = get_logger(__name__)


def run_make(staging_dir: Path, project_part: ProjectPart, target: str) -> None:
    """
    Uruchamia target make w podanej części projektu.
    Bez COMPOSE_PROJECT_NAME testy nie widziałyby działających usług, a cleanup nie usunąłby ich zasobów.
    """
    command = ["make", "-C", str(staging_dir / project_part), target, f"COMPOSE_PROJECT_NAME={STAGING_COMPOSE_PROJECT_NAME}"]
    logger.debug("Running %s", " ".join(command))
    output = run_command(command)
    logger.debug("Make output: %s", output.strip())

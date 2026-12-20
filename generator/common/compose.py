from pathlib import Path

from generator.common.commands import run_command
from generator.settings.config import COMPOSE_FILE_NAME, STAGING_COMPOSE_PROJECT_NAME
from generator.settings.logger import get_logger

logger = get_logger(__name__)


def run_compose(staging_dir: Path, *args: str) -> str:
    """Uruchamia Docker Compose dla projektu w stagingu i zwraca stdout."""
    command = ["docker", "compose", "-p", STAGING_COMPOSE_PROJECT_NAME, "-f", str(staging_dir / COMPOSE_FILE_NAME), *args]
    logger.debug("Running %s", " ".join(command))
    output = run_command(command)
    logger.debug("Docker Compose output: %s", output.strip())

    return output


def remove_compose_project(staging_dir: Path) -> None:
    """
    Usuwa projekt stagingu razem z wolumenami i obrazami.
    Bez --profile "*" zostałyby usługi testowe.
    """
    run_compose(staging_dir, "--profile", "*", "down", "--volumes", "--rmi", "local", "--remove-orphans")


def build_images(staging_dir: Path) -> None:
    """Buduje obrazy projektu, bez testowych."""
    run_compose(staging_dir, "build")


def start_containers(staging_dir: Path) -> None:
    """
    Uruchamia projekt w tle i nie czeka na healthy.
    Lista postępu jest wyłączona, bo zasłania przyczynę błędu.
    """
    run_compose(staging_dir, "--progress", "quiet", "up", "-d")

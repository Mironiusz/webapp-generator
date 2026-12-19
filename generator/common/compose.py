from pathlib import Path

from generator.common.commands import run_command
from generator.settings.config import COMPOSE_FILE_NAME, STAGING_COMPOSE_PROJECT_NAME
from generator.settings.logger import get_logger

logger = get_logger(__name__)


def run_compose(staging_dir: Path, *args: str) -> str:
    """
    Uruchamia Docker Compose z podanymi argumentami dla projektu w stagingu przez run_command i zwraca stdout.
    Nazwę projektu podaje zawsze jawnie jako STAGING_COMPOSE_PROJECT_NAME, a plik compose bierze z roota stagingu, żeby nie zależeć od nazwy katalogu ani od katalogu roboczego.
    Komendę i stdout udanego wywołania loguje na poziomie debug, a wyjście nieudanego loguje run_command.
    Błędy zgłasza tak jak run_command.
    """
    command = ["docker", "compose", "-p", STAGING_COMPOSE_PROJECT_NAME, "-f", str(staging_dir / COMPOSE_FILE_NAME), *args]
    logger.debug("Running %s", " ".join(command))
    output = run_command(command)
    logger.debug("Docker Compose output: %s", output.strip())

    return output


def remove_compose_project(staging_dir: Path) -> None:
    """
    Zatrzymuje projekt Docker Compose stagingu i usuwa jego kontenery, sieci i wolumeny oraz obrazy zbudowane dla tego projektu.
    Usuwa tylko obrazy bez własnej nazwy, bo obrazy budowane przez template packi nie mogą mieć stałych nazw.
    Obejmuje też usługi z profilami i kontenery jednorazowe z docker compose run, bo samo down zostawia je razem z ich obrazami.
    Błędy zgłasza tak jak run_compose.
    """
    run_compose(staging_dir, "--profile", "*", "down", "--volumes", "--rmi", "local", "--remove-orphans")


def build_images(staging_dir: Path) -> None:
    """
    Buduje obrazy usług potrzebnych do uruchomienia projektu Docker Compose stagingu.
    Obrazy testowe pomija.
    Błąd Docker Compose, np. nieudany build, zgłasza jako GeneratorError z przyczyną.
    """
    run_compose(staging_dir, "build")


def start_containers(staging_dir: Path) -> None:
    """
    Uruchamia w tle usługi projektu Docker Compose stagingu.
    Nie czeka, aż backend osiągnie stan healthy.
    Wyłącza listę postępu Docker Compose, żeby nie zasłaniała przyczyny błędu.
    Błąd Docker Compose, np. zajęty port albo nieudana migracja, zgłasza jako GeneratorError z komunikatem Docker Compose.
    """
    run_compose(staging_dir, "--progress", "quiet", "up", "-d")

import subprocess
from collections.abc import Sequence

from generator.common.errors import GeneratorError
from generator.settings.config import COMMAND_ERROR_STDOUT_LINES
from generator.settings.logger import get_logger

logger = get_logger(__name__)


def _describe_failure(stdout: str, stderr: str) -> str:
    """
    Składa opis błędu ze stderr i końcówki stdout.
    Stdout jest potrzebny, bo tam Docker wypisuje nieudany krok builda.
    """
    stdout_tail = "\n".join(stdout.strip().splitlines()[-COMMAND_ERROR_STDOUT_LINES:])
    return "\n".join(output for output in (stderr.strip(), stdout_tail) if output)


def run_command(command: Sequence[str]) -> str:
    """
    Uruchamia komendę i zwraca jej stdout.
    Windows nie zawsze pisze w UTF-8, stąd zamiana niepoprawnych bajtów.
    """
    try:
        result = subprocess.run(command, capture_output=True, check=True, encoding="utf-8", errors="replace")
    except FileNotFoundError as error:
        raise GeneratorError(f"{command[0]} is not installed or not available in PATH") from error
    except subprocess.CalledProcessError as error:
        logger.debug("Failed command stdout: %s", error.stdout.strip())
        logger.debug("Failed command stderr: %s", error.stderr.strip())
        raise GeneratorError(f"Command {' '.join(command)} failed: {_describe_failure(error.stdout, error.stderr)}") from error

    return result.stdout

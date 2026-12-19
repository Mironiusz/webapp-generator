import subprocess
from collections.abc import Sequence

from generator.common.errors import GeneratorError
from generator.settings.config import COMMAND_ERROR_STDOUT_LINES
from generator.settings.logger import get_logger

logger = get_logger(__name__)


def _describe_failure(stdout: str, stderr: str) -> str:
    """
    Składa opis błędu nieudanej komendy ze stderr i z ostatnich linii stdout.
    Stdout jest potrzebny, bo to tam Docker wypisuje wyjście nieudanego kroku builda.
    Pusty strumień pomija.
    """
    stdout_tail = "\n".join(stdout.strip().splitlines()[-COMMAND_ERROR_STDOUT_LINES:])
    return "\n".join(output for output in (stderr.strip(), stdout_tail) if output)


def run_command(command: Sequence[str]) -> str:
    """
    Uruchamia komendę narzędzia, przechwytuje jej wyjście i zwraca stdout.
    Wyjście dekoduje w UTF-8 z zamianą niepoprawnych bajtów, bo komunikaty systemowe na Windowsie bywają w stronie kodowej konsoli.
    Brak narzędzia zgłasza jako GeneratorError z jego nazwą, a niezerowy kod wyjścia jako GeneratorError z komendą, stderr i końcówką stdout.
    Pełne wyjście nieudanej komendy loguje na poziomie debug.
    Przerwania przez użytkownika nie łapie, bo core i cleanup potrzebują po nim innego zachowania.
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

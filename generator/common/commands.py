import subprocess
from collections.abc import Sequence

from generator.common.errors import GeneratorError


def run_command(command: Sequence[str]) -> str:
    """
    Uruchamia komendę narzędzia, przechwytuje jej wyjście i zwraca stdout.
    Wyjście dekoduje w UTF-8 z zamianą niepoprawnych bajtów, bo komunikaty systemowe na Windowsie bywają w stronie kodowej konsoli.
    Brak narzędzia zgłasza jako GeneratorError z jego nazwą, a niezerowy kod wyjścia jako GeneratorError z komendą i stderr.
    Przerwania przez użytkownika nie łapie, bo core i cleanup potrzebują po nim innego zachowania.
    """
    try:
        result = subprocess.run(command, capture_output=True, check=True, encoding="utf-8", errors="replace")
    except FileNotFoundError as error:
        raise GeneratorError(f"{command[0]} is not installed or not available in PATH") from error
    except subprocess.CalledProcessError as error:
        raise GeneratorError(f"Command {' '.join(command)} failed: {error.stderr.strip()}") from error

    return result.stdout

import pytest

from generator.common.commands import run_command
from generator.common.errors import GeneratorError
from generator.settings.config import COMMAND_ERROR_STDOUT_LINES, FILE_LOG_LEVEL

BUILD_STDERR = "failed to solve: process did not complete successfully: exit code: 1"


def test_run_command_raises_generator_error_with_cause_from_stderr(failing_command_factory):
    """Sprawdza, czy przyczyna wypisana tylko na stderr, jak w błędach gita, kończy komunikat GeneratorError, bez pustych linii po pustym stdout (arch 6.10, 7.4)."""
    cause = "fatal: not a git repository (or any of the parent directories): .git"

    with pytest.raises(GeneratorError) as pr:
        run_command(failing_command_factory("", f"{cause}\n"))

    assert str(pr.value).endswith(cause)


def test_run_command_raises_generator_error_with_cause_from_stdout(failing_command_factory):
    """
    Sprawdza, czy przyczyna wypisana tylko na stdout trafia do komunikatu GeneratorError razem ze stderr (arch 6.10, 7.4).
    Tak wygląda nieudany build: na stderr Docker podaje sam kod wyjścia kroku, a błąd pipa albo npm wypisuje na stdout.
    """
    cause = "ERROR: No matching distribution found for fastapi==999.0.0"

    with pytest.raises(GeneratorError) as pr:
        run_command(failing_command_factory(f"{cause}\n", f"{BUILD_STDERR}\n"))

    assert cause in str(pr.value)
    assert BUILD_STDERR in str(pr.value)


def test_run_command_shows_end_of_long_stdout_and_logs_all_of_it(failing_command_factory, caplog):
    """
    Sprawdza, czy z długiego stdout do komunikatu trafiają tylko ostatnie linie, a całość zostaje w logu debug.
    Log nieudanego builda ma setki linii, a przyczyna jest na jego końcu.
    """
    caplog.set_level(FILE_LOG_LEVEL)
    stdout_lines = [f"Build log line {number}" for number in range(1, 501)]
    stdout = "\n".join(stdout_lines)

    with pytest.raises(GeneratorError) as pr:
        run_command(failing_command_factory(f"{stdout}\n", f"{BUILD_STDERR}\n"))

    assert str(pr.value).splitlines()[1:] == stdout_lines[-COMMAND_ERROR_STDOUT_LINES:]
    assert stdout in caplog.text

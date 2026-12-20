import logging
from unittest.mock import Mock, create_autospec

import pytest

from generator.common.errors import CleanupError, GeneratorError, InvalidConfigurationError
from generator.core.core import Core
from generator.settings.config import CONSOLE_LOG_LEVEL, FILE_LOG_LEVEL
from tests.core.helpers import CLEANUP_FAILURES, CONFIG_PATH, LAST_STEP, LOCKED_STAGING_REASON, PROJECT_TESTS_STEP

pytestmark = pytest.mark.usefixtures("stubbed_stages", "fake_pipeline", "fake_cleanup")

STEP_ERROR_REASON = "Backend tests failed: test_login_returns_token"


@pytest.mark.parametrize(("flags", "force"), [([], False), (["--force"], True)], ids=["without_force", "with_force"])
def test_main_passes_arguments_to_core(run_main, monkeypatch, flags, force):
    """
    Sprawdza, czy ścieżka pliku konfiguracyjnego i flaga --force podane w konsoli trafiają do Core (KA-GEN-01, KA-GEN-03, spec 4.2).
    Parametryzacja: uruchomienie bez flagi, uruchomienie z flagą --force.
    """
    core_class = create_autospec(Core)
    monkeypatch.setattr("generator.core.Core", core_class)

    run_main(*flags)

    core_class.assert_called_once_with(CONFIG_PATH, force)


def test_main_exits_with_code_0_after_successful_generation(run_main):
    """Sprawdza, czy po udanej generacji generator kończy działanie kodem wyjścia 0 (arch 6.10)."""
    assert run_main() == 0


def test_main_exits_with_code_0_after_failure_in_last_step(run_main, fake_pipeline):
    """Sprawdza, czy błąd w kroku 14 kończy się kodem wyjścia 0, bo generacja jest wtedy udana (arch 6.9, 6.10)."""
    fake_pipeline.fail_on(LAST_STEP, GeneratorError("Staging directory is locked"))

    assert run_main() == 0


@pytest.mark.parametrize("error_type", [GeneratorError, RuntimeError])
def test_main_exits_with_code_1_after_step_error(run_main, fake_pipeline, error_type):
    """
    Sprawdza, czy błąd kroku kończy się kodem wyjścia 1 (arch 6.10).
    Parametryzacja: GeneratorError, RuntimeError jako błąd w kodzie generatora.
    """
    fake_pipeline.fail_on(PROJECT_TESTS_STEP, error_type(STEP_ERROR_REASON))

    assert run_main() == 1


def test_main_exits_with_code_1_after_error_before_pipeline(run_main, monkeypatch):
    """Sprawdza, czy błąd przed pipeline'em, np. błąd walidacji, kończy się kodem wyjścia 1 (arch 6.10, spec 8)."""
    monkeypatch.setattr(Core, "_validate_config", Mock(side_effect=InvalidConfigurationError("Port 3000 is already in use")))

    assert run_main() == 1


def test_main_exits_with_code_130_after_interruption_in_step(run_main, fake_pipeline):
    """Sprawdza, czy przerwanie generacji przez użytkownika w trakcie kroku kończy się kodem wyjścia 130 (arch 6.10)."""
    fake_pipeline.fail_on(PROJECT_TESTS_STEP, KeyboardInterrupt())

    assert run_main() == 130


def test_main_exits_with_code_130_after_interruption_before_pipeline(run_main, monkeypatch):
    """Sprawdza, czy przerwanie przed pipeline'em, np. ctrl+c w kreatorze, kończy się kodem wyjścia 130 (arch 6.10)."""
    monkeypatch.setattr(Core, "_get_config", Mock(side_effect=KeyboardInterrupt()))

    assert run_main() == 130


def test_main_shows_reason_of_expected_error(run_main, fake_pipeline, caplog):
    """Sprawdza, czy po błędzie przewidzianym użytkownik dostaje komunikat z przyczyną błędu podaną przez krok (arch 6.10, 7.4)."""
    fake_pipeline.fail_on(PROJECT_TESTS_STEP, GeneratorError(STEP_ERROR_REASON))

    run_main()

    assert any(STEP_ERROR_REASON in record.getMessage() for record in caplog.records if record.levelno == logging.ERROR)


def test_main_shows_interruption_message(run_main, fake_pipeline, caplog):
    """Sprawdza, czy po przerwaniu przez użytkownika komunikat mówi o przerwaniu generacji (arch 6.10)."""
    fake_pipeline.fail_on(PROJECT_TESTS_STEP, KeyboardInterrupt())

    run_main()

    assert any("interrupted" in record.getMessage().lower() for record in caplog.records if record.levelno == logging.ERROR)


def test_main_shows_internal_error_message_and_logs_stack_trace(run_main, fake_pipeline, caplog):
    """Sprawdza, czy po błędzie nieprzewidzianym użytkownik dostaje komunikat o błędzie wewnętrznym, a do logu trafia pełny ślad stosu (arch 6.10)."""
    caplog.set_level(FILE_LOG_LEVEL)
    error = RuntimeError("Unexpected error in step")
    fake_pipeline.fail_on(PROJECT_TESTS_STEP, error)

    run_main()

    assert any("internal error" in record.getMessage().lower() for record in caplog.records if record.levelno == logging.ERROR)
    assert any(record.exc_info is not None and record.exc_info[1] is error for record in caplog.records)


def test_main_does_not_show_stack_trace_of_internal_error_in_console(run_main, fake_pipeline, caplog):
    """Sprawdza, czy ślad stosu błędu nieprzewidzianego ma poziom niższy niż konsola, więc trafia tylko do pliku logu (arch 6.10)."""
    caplog.set_level(FILE_LOG_LEVEL)
    fake_pipeline.fail_on(PROJECT_TESTS_STEP, RuntimeError("Unexpected error in step"))

    run_main()

    assert [record.levelname for record in caplog.records if record.exc_info is not None and record.levelno >= CONSOLE_LOG_LEVEL] == []


def test_main_warns_that_staging_was_not_removed_when_cleanup_fails_after_last_step(run_main, fake_pipeline, fake_cleanup, caplog):
    """Sprawdza, czy po błędzie w kroku 14 i nieudanym cleanupie użytkownik dostaje ostrzeżenie, że staging nie został usunięty (arch 6.9)."""
    fake_pipeline.fail_on(LAST_STEP, GeneratorError("Staging directory is locked"))
    fake_cleanup.fail_with(CleanupError(LOCKED_STAGING_REASON))

    run_main()

    assert any("not removed" in record.getMessage() for record in caplog.records if record.levelno == logging.WARNING)


@pytest.mark.parametrize("cleanup_failure", CLEANUP_FAILURES)
def test_main_shows_original_error_before_cleanup_failure(run_main, fake_pipeline, fake_cleanup, caplog, cleanup_failure):
    """
    Sprawdza, czy przy nieudanym albo przerwanym cleanupie użytkownik dostaje najpierw pierwotny błąd kroku, a potem informację, że cleanup się nie udał albo został przerwany (arch 6.10).
    Parametryzacja: CleanupError jako zablokowany plik na Windowsie, RuntimeError jako błąd w kodzie cleanupu, KeyboardInterrupt jako ctrl+c w trakcie cleanupu.
    """
    fake_pipeline.fail_on(PROJECT_TESTS_STEP, GeneratorError(STEP_ERROR_REASON))
    fake_cleanup.fail_with(cleanup_failure())

    run_main()

    assert STEP_ERROR_REASON in caplog.text
    assert "cleanup" in caplog.text.partition(STEP_ERROR_REASON)[2].lower()


def test_main_does_not_show_stack_trace_for_expected_error(run_main, fake_pipeline, caplog):
    """Sprawdza, czy błąd przewidziany, np. zajęty port albo nieudany test, kończy się samym komunikatem bez śladu stosu, bo to nie jest błąd w kodzie generatora."""
    fake_pipeline.fail_on(PROJECT_TESTS_STEP, GeneratorError(STEP_ERROR_REASON))

    run_main()

    assert all(record.exc_info is None for record in caplog.records)

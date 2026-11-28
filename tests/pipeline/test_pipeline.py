import pytest

from generator.common.errors import GeneratorError, PipelineError
from generator.settings.config import CONSOLE_LOG_LEVEL


def test_pipeline_runs_steps_in_order_and_stops_after_last_step(fake_steps_pipeline):
    """Sprawdza, czy pipeline idzie tylko w przód, wykonuje kroki w kolejności z listy kroków, zwraca ich numery od 1 do 14 i kończy iterację po kroku 14 (arch 5.2, 7.2, 7.5)."""
    all_steps = list(range(1, 15))
    pipeline = fake_steps_pipeline.pipeline

    step_numbers = list(pipeline)

    with pytest.raises(StopIteration):
        next(pipeline)
    assert step_numbers == all_steps
    assert fake_steps_pipeline.executed == all_steps


def test_pipeline_reports_step_before_running_it(fake_steps_pipeline, caplog):
    """Sprawdza, czy pipeline podaje numer i nazwę kroku, zanim krok się zacznie, bo kroki weryfikacji mogą trwać długo (arch 6.3)."""
    caplog.set_level(CONSOLE_LOG_LEVEL)
    pipeline = fake_steps_pipeline.pipeline

    list(pipeline)

    unreported_steps = [
        number for number, step in enumerate(pipeline.steps, start=1) if not any(str(number) in message and step.name in message for message in fake_steps_pipeline.log_before_step[number])
    ]
    assert unreported_steps == []


@pytest.mark.parametrize("failed_step", [1, 14])
def test_pipeline_passes_number_name_and_error_of_failed_step(fake_steps_pipeline, failed_step):
    """
    Sprawdza, czy po błędzie kroku pipeline przekazuje do core numer i nazwę kroku oraz treść błędu (arch 6.10).
    Parametryzacja: pierwszy i ostatni krok.
    """
    error = GeneratorError("Port 5432 is already in use")
    fake_steps_pipeline.fail_on(failed_step, error)
    pipeline = fake_steps_pipeline.pipeline

    with pytest.raises(PipelineError) as pr:
        list(pipeline)

    assert pr.value.step_nr == failed_step
    assert pr.value.step_name == pipeline.steps[failed_step - 1].name
    assert pr.value.__cause__ is error
    assert str(error) in str(pr.value)


def test_pipeline_passes_interruption_without_changing_it(fake_steps_pipeline):
    """Sprawdza, czy KeyboardInterrupt z kroku wychodzi z pipeline'u jako KeyboardInterrupt, a nie zwykły błąd, bo inaczej core nie rozpozna przerwania przez użytkownika."""
    interruption = KeyboardInterrupt()
    fake_steps_pipeline.fail_on(7, interruption)

    with pytest.raises(KeyboardInterrupt) as pr:
        list(fake_steps_pipeline.pipeline)

    assert pr.value is interruption


def test_pipeline_passes_unexpected_error_without_changing_it(fake_steps_pipeline):
    """
    Sprawdza, czy błąd nieprzewidziany z kroku, np. RuntimeError, wychodzi z pipeline'u bez zmian, a nie jako PipelineError (arch 6.10, 7.4).
    Owinięty w PipelineError błąd w kodzie generatora wyglądałby jak błąd przewidziany.
    """
    error = RuntimeError("Unexpected error in step")
    fake_steps_pipeline.fail_on(7, error)

    with pytest.raises(RuntimeError) as pr:
        list(fake_steps_pipeline.pipeline)

    assert pr.value is error

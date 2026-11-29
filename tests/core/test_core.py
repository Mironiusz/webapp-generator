from unittest.mock import Mock

import pytest

from generator.common.errors import CleanupError, GeneratorError
from generator.configuration.schema import ConfigFile
from generator.core.core import Core
from tests.configuration.helpers import write_config_file
from tests.core.helpers import CLEANUP_FAILURES, LAST_STEP, LOCKED_STAGING_REASON, PROJECT_TESTS_STEP, catch_run_generator

ALL_STEPS = list(range(1, LAST_STEP + 1))

STEPS_BEFORE_LAST = ALL_STEPS[:-1]

ERROR_TYPES = [
    pytest.param(GeneratorError, id="expected_error"),
    pytest.param(RuntimeError, id="unexpected_error"),
    pytest.param(KeyboardInterrupt, id="interruption"),
]

STAGES_BEFORE_PIPELINE = ["_load_available_packs", "_get_config", "_normalize_config", "_validate_config", "_create_generation_plan"]

RUN_WITH_FAKES = pytest.mark.usefixtures("stubbed_stages", "fake_pipeline", "fake_cleanup")


def test_get_config_returns_config_for_frontend_and_backend_from_registry(core, config_data, core_config_path):
    """
    Sprawdza, czy konfiguracja z packiem frontendu i packiem backend-db z rejestru przechodzi sprawdzenie packów i jest zwracana bez zmian (arch 6.4, 13.7.3).
    To pozytywny odpowiednik KA-NEG-01 i KA-NEG-02, czyli sprawdzenie, że Core nie odrzuca poprawnej pary.
    """
    write_config_file(core_config_path, config_data)

    config_file = core._get_config()

    assert config_file == ConfigFile.model_validate(config_data)


@pytest.mark.parametrize("frontend", ["unknown_pack", "test_backend"])
def test_get_config_raises_on_unknown_frontend(core, config_data, core_config_path, frontend):
    """
    Sprawdza, czy frontend spoza rejestru albo pack, który nie jest packiem frontendu, kończy się błędem GeneratorError z nazwą packa w komunikacie (KA-NEG-01, spec 8).
    Parametryzacja: nazwa spoza rejestru, nazwa packa backend-db.
    """
    write_config_file(core_config_path, {**config_data, "frontend": frontend})

    with pytest.raises(GeneratorError) as pr:
        core._get_config()

    assert frontend in str(pr.value)


@pytest.mark.parametrize("backend", ["unknown_pack", "test_frontend"])
def test_get_config_raises_on_unknown_backend(core, config_data, core_config_path, backend):
    """
    Sprawdza, czy backend spoza rejestru albo pack, który nie jest packiem backend-db, kończy się błędem GeneratorError z nazwą packa w komunikacie (KA-NEG-02, spec 8).
    Parametryzacja: nazwa spoza rejestru, nazwa packa frontendu.
    """
    write_config_file(core_config_path, {**config_data, "backend": backend})

    with pytest.raises(GeneratorError) as pr:
        core._get_config()

    assert backend in str(pr.value)


@RUN_WITH_FAKES
def test_run_generator_runs_all_pipeline_steps_in_order(fake_pipeline):
    """Sprawdza, czy po udanych krokach core przechodzi przez wszystkie 14 kroków pipeline'u w kolejności z listy kroków (arch 6.9, 7.2, 7.5)."""
    Core().run_generator()

    assert fake_pipeline.executed == ALL_STEPS


@RUN_WITH_FAKES
def test_run_generator_runs_pipeline_with_plan_from_planning(stubbed_stages, fake_pipeline):
    """Sprawdza, czy core uruchamia pipeline z planem generacji zwróconym przez planowanie (arch 6.9, 7.6)."""
    Core().run_generator()

    assert fake_pipeline.generation_plan is stubbed_stages


@RUN_WITH_FAKES
def test_run_generator_does_not_run_cleanup_after_successful_generation(fake_cleanup):
    """Sprawdza, czy po udanej generacji core nie uruchamia cleanupu, bo staging usuwa wtedy krok 14 (arch 7.2, 8.2)."""
    Core().run_generator()

    assert fake_cleanup.runs == 0


@RUN_WITH_FAKES
@pytest.mark.parametrize("failed_step", STEPS_BEFORE_LAST)
def test_run_generator_does_not_run_steps_after_failed_step(fake_pipeline, failed_step):
    """
    Sprawdza, czy po błędzie kroku core nie uruchamia żadnego kolejnego kroku ani nie powtarza kroku, który się nie udał (arch 5.2, 6.10, 7.3).
    Parametryzacja: błąd w każdym kroku oprócz kroku 14, który ma osobną regułę.
    """
    fake_pipeline.fail_on(failed_step, GeneratorError("Step failed"))

    catch_run_generator()

    assert fake_pipeline.executed == ALL_STEPS[:failed_step]


@RUN_WITH_FAKES
@pytest.mark.parametrize("failed_step", STEPS_BEFORE_LAST)
def test_run_generator_runs_cleanup_after_failed_step(fake_pipeline, fake_cleanup, failed_step):
    """
    Sprawdza, czy po błędzie kroku core uruchamia raz cleanup całego runa (arch 6.10, 8.1, 8.2, KA-IDEMP-02).
    Parametryzacja: błąd w każdym kroku oprócz kroku 14, który ma osobną regułę.
    """
    fake_pipeline.fail_on(failed_step, GeneratorError("Step failed"))

    catch_run_generator()

    assert fake_cleanup.runs == 1


@RUN_WITH_FAKES
@pytest.mark.parametrize("error_type", ERROR_TYPES)
def test_run_generator_runs_cleanup_after_error_of_any_type(fake_pipeline, fake_cleanup, error_type):
    """
    Sprawdza, czy core uruchamia cleanup tak samo po błędzie przewidzianym, nieprzewidzianym i po przerwaniu przez użytkownika (arch 6.10, 8.1).
    Parametryzacja: GeneratorError, RuntimeError jako błąd w kodzie generatora, KeyboardInterrupt jako ctrl+c.
    """
    fake_pipeline.fail_on(PROJECT_TESTS_STEP, error_type())

    catch_run_generator()

    assert fake_cleanup.runs == 1


@RUN_WITH_FAKES
@pytest.mark.parametrize("error_type", ERROR_TYPES)
def test_run_generator_raises_step_error_after_cleanup(fake_pipeline, error_type):
    """
    Sprawdza, czy core nie połyka błędu kroku, tylko po cleanupie ten sam wyjątek wychodzi z run_generator (arch 6.10, 7.3).
    Parametryzacja: GeneratorError, RuntimeError jako błąd w kodzie generatora, KeyboardInterrupt jako ctrl+c.
    """
    error = error_type()
    fake_pipeline.fail_on(PROJECT_TESTS_STEP, error)

    assert catch_run_generator() is error


@RUN_WITH_FAKES
@pytest.mark.parametrize("failing_stage", STAGES_BEFORE_PIPELINE)
def test_run_generator_does_not_start_pipeline_after_error_before_pipeline(fake_pipeline, monkeypatch, failing_stage):
    """
    Sprawdza, czy błąd przed pipeline'em kończy run bez uruchomienia żadnego kroku, więc generator nic nie zapisuje (arch 6.10, KA-GEN-04).
    Parametryzacja: tworzenie rejestru template packów, wczytanie konfiguracji, normalizacja, walidacja i planowanie.
    """
    monkeypatch.setattr(Core, failing_stage, Mock(side_effect=GeneratorError("Stage failed")))

    catch_run_generator()

    assert fake_pipeline.executed == []


@RUN_WITH_FAKES
@pytest.mark.parametrize("error_type", ERROR_TYPES)
@pytest.mark.parametrize("failing_stage", STAGES_BEFORE_PIPELINE)
def test_run_generator_does_not_run_cleanup_after_error_before_pipeline(fake_cleanup, monkeypatch, failing_stage, error_type):
    """
    Sprawdza, czy błąd albo przerwanie przed pipeline'em nie uruchamia cleanupu, bo nic jeszcze nie powstało (arch 6.10).
    Parametryzacja: każdy etap przed pipeline'em, GeneratorError, RuntimeError jako błąd w kodzie generatora, KeyboardInterrupt jako ctrl+c, np. w kreatorze.
    """
    monkeypatch.setattr(Core, failing_stage, Mock(side_effect=error_type()))

    catch_run_generator()

    assert fake_cleanup.runs == 0


@RUN_WITH_FAKES
@pytest.mark.parametrize("cleanup_failure", CLEANUP_FAILURES)
@pytest.mark.parametrize("error_type", ERROR_TYPES)
def test_run_generator_raises_original_error_when_cleanup_fails(fake_pipeline, fake_cleanup, error_type, cleanup_failure):
    """
    Sprawdza, czy błąd albo przerwanie cleanupu kończy cleanup i nie przykrywa pierwotnego błędu, czyli z run_generator wychodzi błąd kroku, a nie wyjątek z cleanupu (arch 6.10, 8.4).
    Parametryzacja: w kroku GeneratorError, RuntimeError jako błąd w kodzie generatora i KeyboardInterrupt jako ctrl+c, np. w trakcie builda.
    W cleanupie CleanupError jako zablokowany plik na Windowsie, RuntimeError jako błąd w kodzie cleanupu i KeyboardInterrupt jako ctrl+c w trakcie długiego usuwania zasobów Dockera.
    """
    error = error_type()
    fake_pipeline.fail_on(PROJECT_TESTS_STEP, error)
    fake_cleanup.fail_with(cleanup_failure())

    assert catch_run_generator() is error
    assert fake_cleanup.runs == 1


@RUN_WITH_FAKES
@pytest.mark.parametrize("error_type", ERROR_TYPES)
def test_run_generator_does_not_raise_after_failure_in_last_step(fake_pipeline, error_type):
    """
    Sprawdza, czy błąd albo przerwanie w kroku 14 nie oznacza nieudanej generacji, bo po kroku 13 projekt jest już w katalogu projektu (arch 6.9).
    Parametryzacja: GeneratorError, RuntimeError jako błąd w kodzie generatora, KeyboardInterrupt jako ctrl+c.
    """
    fake_pipeline.fail_on(LAST_STEP, error_type())

    assert catch_run_generator() is None


@RUN_WITH_FAKES
def test_run_generator_runs_cleanup_after_failure_in_last_step(fake_pipeline, fake_cleanup):
    """Sprawdza, czy po błędzie w kroku 14 core i tak uruchamia cleanup (arch 6.9)."""
    fake_pipeline.fail_on(LAST_STEP, GeneratorError("Staging directory is locked"))

    catch_run_generator()

    assert fake_cleanup.runs == 1


@RUN_WITH_FAKES
def test_run_generator_does_not_raise_when_cleanup_fails_after_failure_in_last_step(fake_pipeline, fake_cleanup):
    """Sprawdza, czy generacja jest udana, gdy po błędzie w kroku 14 cleanup też się nie uda, np. bo inny program na Windowsie trzyma otwarty plik w stagingu (arch 6.9)."""
    fake_pipeline.fail_on(LAST_STEP, GeneratorError("Staging directory is locked"))
    fake_cleanup.fail_with(CleanupError(LOCKED_STAGING_REASON))

    assert catch_run_generator() is None

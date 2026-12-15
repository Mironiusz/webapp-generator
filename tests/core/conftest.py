from __future__ import annotations

import runpy
from collections.abc import Callable, Iterator
from pathlib import Path
from typing import Any, Self
from unittest.mock import Mock

import pytest

from generator.configuration.schema import ConfigFile, NormalizedConfig
from generator.core.core import Core
from generator.planning.schema import GenerationPlan
from tests.core.helpers import CONFIG_PATH, LAST_STEP, PROJECT_DIR_STEP

MAIN_PATH = Path(__file__).resolve().parents[2] / "main.py"


class FakePipeline:
    """
    Atrapa Pipeline'u z 14 krokami, które tylko zapisują swój numer, a wybrany krok rzuca podany wyjątek.
    Po udanym kroku 13 atrapa ustawia project_dir_ready tak jak prawdziwy pipeline.
    """

    def __init__(self) -> None:
        self.generation_plan: GenerationPlan | None = None
        self.executed: list[int] = []
        self.project_dir_ready = False
        self._errors_by_step: dict[int, BaseException] = {}

    def create(self, generation_plan: GenerationPlan) -> Self:
        """Zastępuje w core konstruktor Pipeline'u, czyli zapisuje plan generacji i zwraca atrapę."""
        self.generation_plan = generation_plan
        return self

    def fail_on(self, step_number: int, error: BaseException) -> None:
        """Ustawia krok, który po starcie rzuci podany wyjątek."""
        self._errors_by_step[step_number] = error

    def __iter__(self) -> Iterator[int]:
        """Wykonuje po kolei sztuczne kroki i zwraca ich numery liczone od 1."""
        for number in range(1, LAST_STEP + 1):
            self.executed.append(number)
            if number in self._errors_by_step:
                raise self._errors_by_step[number]
            if number == PROJECT_DIR_STEP:
                self.project_dir_ready = True
            yield number


class FakeCleanup:
    """Atrapa Cleanup, która liczy uruchomienia cleanupu i może rzucić podany wyjątek."""

    def __init__(self) -> None:
        self.runs = 0
        self._error: BaseException | None = None

    def create(self, _staging_dir: Path) -> Self:
        """Zastępuje w core konstruktor Cleanup i zwraca atrapę."""
        return self

    def fail_with(self, error: BaseException) -> None:
        """Ustawia wyjątek, który rzuci cleanup."""
        self._error = error

    def run_cleanup(self) -> None:
        """Zapisuje uruchomienie cleanupu i rzuca ustawiony wyjątek, jeśli cleanup go dostał."""
        self.runs += 1
        if self._error is not None:
            raise self._error


@pytest.fixture
def fake_template_packs(monkeypatch) -> Path:
    """Patchuje ścieżkę do template packów ścieżką do testowych template packów."""
    fake_path = Path(__file__).resolve().parents[1] / "data" / "template_packs"
    monkeypatch.setattr("generator.registry.resolver.TEMPLATE_PACKS_PATH", fake_path)
    return fake_path


@pytest.fixture
def tmp_template_packs(tmp_path, monkeypatch) -> Path:
    """Patchuje ścieżkę do template packów pustym katalogiem tymczasowym."""
    monkeypatch.setattr("generator.registry.resolver.TEMPLATE_PACKS_PATH", tmp_path)
    return Path(tmp_path)


@pytest.fixture
def core(request, config_path: Path) -> Core:
    """
    Zwraca Core z rejestrem wczytanym z testowych template packów, tak jak robi to run_generator() przed wczytaniem konfiguracji.
    Core czyta plik konfiguracyjny z config_path, więc test zapisuje go pod tą ścieżką.
    Fixture fake_template_packs jest pobierany przez request, bo potrzebna jest tylko podmiana ścieżki do template packów, a nieużyty argument zgłasza ruff.
    """
    request.getfixturevalue("fake_template_packs")
    core = Core(config_path, force=False)
    core.available_packs = core._load_available_packs()
    return core


@pytest.fixture
def previous_project_file(normalized_config_data: dict[str, Any]) -> Path:
    """Tworzy niepusty katalog projektu, jaki zostaje po poprzedniej generacji, i zwraca ścieżkę pliku, który w nim leży."""
    project = normalized_config_data["project"]
    project_dir = Path(project["output_dir"], project["name"])
    project_dir.mkdir()
    file = project_dir / "README.md"
    file.write_text("previous project", encoding="utf-8")
    return file


@pytest.fixture
def stubbed_stages(monkeypatch) -> GenerationPlan:
    """
    Podmienia w Core etapy przed pipeline'em tak, żeby zwracały gotowe dane bez czytania template packów i pliku konfiguracyjnego.
    Zwraca plan generacji, który zwraca podmienione planowanie.
    Etapy są podmieniane na klasie, bo main.py tworzy własny Core.
    """
    normalized_config = Mock(spec=NormalizedConfig)
    generation_plan = Mock(spec=GenerationPlan)
    stage_results = {
        "_load_available_packs": {},
        "_get_config": Mock(spec=ConfigFile),
        "_normalize_config": normalized_config,
        "_validate_config": normalized_config,
        "_create_generation_plan": generation_plan,
    }
    for stage, result in stage_results.items():
        monkeypatch.setattr(Core, stage, Mock(return_value=result))
    return generation_plan


@pytest.fixture
def fake_pipeline(monkeypatch) -> FakePipeline:
    """
    Podmienia Pipeline w core na atrapę z 14 sztucznymi krokami i ją zwraca.
    W atrapie można ustawić krok, który rzuci podany wyjątek, i odczytać numery wykonanych kroków oraz plan generacji, z którym core ją utworzył.
    Po udanym kroku 13 atrapa ustawia project_dir_ready tak jak prawdziwy pipeline, bo od tej flagi zależy w core wyjątek dla kroku 14.
    """
    fake = FakePipeline()
    monkeypatch.setattr("generator.core.core.Pipeline", fake.create)
    return fake


@pytest.fixture
def fake_cleanup(monkeypatch) -> FakeCleanup:
    """
    Podmienia Cleanup w core na atrapę i ją zwraca.
    Atrapa liczy uruchomienia cleanupu i może rzucić podany wyjątek.
    """
    fake = FakeCleanup()
    monkeypatch.setattr("generator.core.core.Cleanup", fake.create)
    return fake


@pytest.fixture
def run_main(monkeypatch, tmp_path) -> Callable[..., int | str | None]:
    """
    Zwraca funkcję, która uruchamia main.py tak jak z konsoli i zwraca kod wyjścia.
    main.py działa w tmp_path i bez konfiguracji loggera, żeby nie pisać do log/generator.log i żeby komunikaty trafiały do caplog.
    main.py dostaje CONFIG_PATH i flagi podane w wywołaniu funkcji, bo bez podmiany sys.argv parsowałby argumenty pytesta.
    """
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr("generator.settings.logger.configure_logging", lambda: None)

    def run(*flags: str) -> int | str | None:
        """Uruchamia main.py jako skrypt i zwraca kod z SystemExit albo 0, gdy main.py kończy się bez niego."""
        monkeypatch.setattr("sys.argv", [str(MAIN_PATH), str(CONFIG_PATH), *flags])
        try:
            runpy.run_path(str(MAIN_PATH), run_name="__main__")
        except SystemExit as e:
            return e.code
        return 0

    return run

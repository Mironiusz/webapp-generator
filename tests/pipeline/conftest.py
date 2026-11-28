from string import ascii_uppercase
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from generator.pipeline.pipeline import Pipeline
from generator.planning.schema import GenerationPlan


class FakeSteps:
    """
    Podmienia kroki Pipeline'u na sztuczne, po jednym za każdy prawdziwy krok.
    Sztuczny krok zapisuje swój numer i komunikaty z logu od startu poprzedniego kroku, a wybrany krok rzuca podany wyjątek.
    Kroki są podmieniane przez monkeypatch, bo sztuczny krok nie jest tego samego typu co prawdziwy.
    """

    def __init__(self, pipeline: Pipeline, caplog: pytest.LogCaptureFixture, monkeypatch: pytest.MonkeyPatch) -> None:
        self.pipeline = pipeline
        self.executed: list[int] = []
        self.log_before_step: dict[int, list[str]] = {}
        self._caplog = caplog
        self._logged_count = 0
        self._errors_by_step: dict[int, BaseException] = {}
        monkeypatch.setattr(pipeline, "steps", [self._create_step(number) for number in range(1, len(pipeline.steps) + 1)])

    def fail_on(self, step_number: int, error: BaseException) -> None:
        """Ustawia krok, który po starcie rzuci podany wyjątek."""
        self._errors_by_step[step_number] = error

    def _create_step(self, number: int) -> SimpleNamespace:
        """Tworzy sztuczny krok z nazwą bez cyfr, żeby numer kroku w komunikacie nie pomylił się z cyfrą w nazwie."""
        return SimpleNamespace(name=f"Fake step {ascii_uppercase[number - 1]}", run=lambda: self._run(number))

    def _run(self, number: int) -> None:
        """Zapisuje start kroku razem z komunikatami z logu od startu poprzedniego kroku i rzuca ustawiony wyjątek, jeśli krok go dostał."""
        records = self._caplog.records
        self.log_before_step[number] = [record.getMessage() for record in records[self._logged_count :]]
        self._logged_count = len(records)
        self.executed.append(number)
        if number in self._errors_by_step:
            raise self._errors_by_step[number]


@pytest.fixture
def fake_steps_pipeline(caplog, monkeypatch):
    """
    Zwraca FakeSteps z Pipeline'em, w którym każdy z 14 prawdziwych kroków jest podmieniony na sztuczny.
    Plan generacji jest atrapą, bo sztuczne kroki go nie czytają.
    """
    return FakeSteps(Pipeline(Mock(spec=GenerationPlan)), caplog, monkeypatch)

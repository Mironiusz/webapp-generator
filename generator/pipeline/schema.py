from collections.abc import Callable
from dataclasses import dataclass


@dataclass(frozen=True)
class PipelineStep:
    """Krok pipeline'u."""

    name: str
    run: Callable[[], None]

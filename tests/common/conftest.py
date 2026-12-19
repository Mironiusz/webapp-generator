import sys
from collections.abc import Callable
from pathlib import Path

import pytest


@pytest.fixture
def failing_command_factory(tmp_path: Path) -> Callable[[str, str], list[str]]:
    """
    Zwraca funkcję tworzącą komendę, która wypisuje podane stdout i stderr i kończy się kodem 1, jak nieudane narzędzie.
    Skrypt leży w pliku, a nie w argumencie komendy, bo komunikat błędu zawiera całą komendę i wypisywany tekst byłby w nim zawsze.
    """

    def create_command(stdout: str, stderr: str) -> list[str]:
        """Zapisuje skrypt w tmp_path i zwraca komendę, która go uruchamia."""
        script_path = tmp_path / "failing_tool.py"
        script_path.write_text(f"import sys\n\nsys.stdout.write({stdout!r})\nsys.stderr.write({stderr!r})\nsys.exit(1)\n", encoding="utf-8")
        return [sys.executable, str(script_path)]

    return create_command

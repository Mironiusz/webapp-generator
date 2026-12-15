from pathlib import Path

import pytest

from generator.cli.arguments import Args, parse_arguments


def test_parse_arguments_returns_config_path_without_force():
    """Sprawdza, czy sama ścieżka pliku konfiguracyjnego wystarcza do trybu pliku, a force jest wtedy wyłączone (KA-GEN-03, spec 4.2)."""
    assert parse_arguments(["config.yaml"]) == Args(config_path=Path("config.yaml"), force=False)


@pytest.mark.parametrize("args", [["config.yaml", "--force"], ["--force", "config.yaml"]], ids=["force_after_path", "force_before_path"])
def test_parse_arguments_returns_force_when_flag_is_given(args):
    """
    Sprawdza, czy flaga --force włącza force i nie zmienia ścieżki pliku konfiguracyjnego (spec 4.2, arch 10.2).
    Parametryzacja: flaga po ścieżce, flaga przed ścieżką.
    """
    assert parse_arguments(args) == Args(config_path=Path("config.yaml"), force=True)


def test_parse_arguments_exits_with_error_without_config_path():
    """Sprawdza, czy uruchomienie bez pliku konfiguracyjnego kończy się kodem wyjścia 2, dopóki CLI nie ma trybu kreatora (KA-NEG-04, arch 6.10)."""
    with pytest.raises(SystemExit) as pr:
        parse_arguments([])

    assert pr.value.code == 2


@pytest.mark.parametrize("args", [["config.yaml", "--forc"], [r"C:\moje", r"projekty\config.yaml"]], ids=["typo_in_force", "unquoted_path_with_space"])
def test_parse_arguments_exits_with_error_for_unrecognized_arguments(args):
    """
    Sprawdza, czy nierozpoznany argument kończy się kodem wyjścia 2, a nie jest pomijany albo zgadywany (arch 6.10).
    Parametryzacja: literówka we fladze, która nie może włączyć zgody na usunięcie zawartości katalogu projektu, i ścieżka ze spacją podana w konsoli bez cudzysłowów.
    """
    with pytest.raises(SystemExit) as pr:
        parse_arguments(args)

    assert pr.value.code == 2

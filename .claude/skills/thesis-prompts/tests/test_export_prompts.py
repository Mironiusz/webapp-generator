from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path
from types import ModuleType
from typing import Any

import pytest

SCRIPT_PATH = Path(__file__).resolve().parents[1] / "scripts" / "export_prompts.py"
SESSION = "11111111-2222-3333-4444-555555555555"
HUMAN = {"kind": "human"}
SHAPE_COMMAND = "<command-message>thesis-plan-shape</command-message>\n<command-name>/thesis-plan-shape</command-name>\n<command-args>pack C:60</command-args>"


@pytest.fixture
def script(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> ModuleType:
    """Ładuje skrypt z katalogiem transkryptów podmienionym na tymczasowy."""
    spec = importlib.util.spec_from_file_location("export_prompts", SCRIPT_PATH)
    assert spec is not None
    assert spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    monkeypatch.setitem(sys.modules, "export_prompts", module)
    spec.loader.exec_module(module)
    monkeypatch.setattr(module, "TRANSCRIPTS_DIR", tmp_path / "projects")
    return module


def _user(second: int, content: object, **extra: object) -> dict[str, Any]:
    """Tworzy rekord wiadomości użytkownika."""
    return {"type": "user", "timestamp": f"2026-12-15T09:00:{second:02}.000Z", "message": {"content": content}, **extra}


def _assistant(second: int, *content: dict[str, Any], model: str = "claude-test") -> dict[str, Any]:
    """Tworzy rekord odpowiedzi agenta."""
    return {"type": "assistant", "timestamp": f"2026-12-15T09:00:{second:02}.000Z", "message": {"model": model, "content": list(content)}}


def _export(script: ModuleType, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, records: list[dict[str, Any]], *arguments: str) -> str:
    """Zapisuje transkrypt, odpala skrypt jak z linii poleceń i zwraca treść `PROMPTS.md`."""
    transcript = tmp_path / "projects" / "projekt" / f"{SESSION}.jsonl"
    transcript.parent.mkdir(parents=True, exist_ok=True)
    transcript.write_text("\n".join(json.dumps(record) for record in records), encoding="utf-8")
    initiative = tmp_path / "plans" / "pack"
    initiative.mkdir(parents=True, exist_ok=True)
    monkeypatch.setattr(sys, "argv", ["export_prompts.py", str(initiative), "--session", SESSION, *arguments])
    script.main()
    return (initiative / "PROMPTS.md").read_text(encoding="utf-8")


def test_keeps_only_text_written_by_the_user(script: ModuleType, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Pilnuje, że do pliku trafiają moje słowa z literówkami, a nie teksty aplikacji i narzędzi."""
    answers = {"questions": [], "answers": {"Gdzie trzymać token?": "W pamięci"}, "annotations": {"Gdzie trzymać token?": {"notes": "na razie"}}}
    text = _export(
        script,
        tmp_path,
        monkeypatch,
        [
            _user(0, SHAPE_COMMAND),
            _user(1, "zrób to dobze<system-reminder>dopisek aplikacji</system-reminder>", origin=HUMAN),
            _user(2, "streszczenie rozmowy", isCompactSummary=True),
            _user(3, "powiadomienie o zadaniu", origin={"kind": "task-notification"}),
            _user(4, [{"type": "tool_result", "content": "wynik narzędzia"}]),
            _user(5, [{"type": "image"}, {"type": "text", "text": "zobacz ekran"}], origin=HUMAN),
            _user(6, [{"type": "tool_result", "content": "odpowiedzi"}], toolUseResult=answers),
            _user(7, "wiadomość subagenta", origin=HUMAN, isSidechain=True),
            {"type": "attachment", "timestamp": "2026-12-15T09:00:08.000Z", "attachment": {"type": "queued_command", "prompt": "jednak stop", "origin": HUMAN}},
            {"type": "attachment", "timestamp": "2026-12-15T09:00:09.000Z", "attachment": {"type": "queued_command", "prompt": "koniec zadania", "origin": {"kind": "peer"}}},
        ],
    )

    assert text.count("\n## ") == 5
    assert "```text\nzrób to dobze\n```" in text
    assert "[obraz]\nzobacz ekran" in text
    assert "Pytanie: Gdzie trzymać token?\nOdpowiedź: W pamięci\nNotatka: na razie" in text
    assert "Rodzaj: wiadomość w trakcie pracy." in text
    assert "jednak stop" in text

    for foreign in ("dopisek", "streszczenie", "powiadomienie", "wynik narzędzia", "subagenta", "koniec zadania"):
        assert foreign not in text


def test_assigns_stage_and_model(script: ModuleType, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Pilnuje, że etap wynika z ostatnio uruchomionego skilla, a model z pierwszej odpowiedzi."""
    text = _export(
        script,
        tmp_path,
        monkeypatch,
        [
            _user(3, SHAPE_COMMAND),
            _assistant(4, {"type": "text", "text": "błąd"}, model="<synthetic>"),
            _assistant(5, {"type": "tool_use", "name": "Skill", "input": {"skill": "thesis-plan-prd"}}, model="claude-b"),
            _user(6, "akceptuję", origin=HUMAN),
        ],
    )

    assert "Etap: shape. Rodzaj: wywołanie skilla. Model: claude-b." in text
    assert "/thesis-plan-shape pack C:60" in text
    assert "Etap: PRD i plan. Rodzaj: wiadomość. Model: brak odpowiedzi." in text


def test_second_run_adds_only_new_entries(script: ModuleType, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Pilnuje, że treść zredagowana ręcznie nie wraca przy kolejnym uruchomieniu."""
    first = _user(1, "hasło to tajne123", origin=HUMAN)
    start = _user(0, SHAPE_COMMAND)
    _export(script, tmp_path, monkeypatch, [start, first])
    output = tmp_path / "plans" / "pack" / "PROMPTS.md"
    output.write_text(output.read_text(encoding="utf-8").replace("hasło to tajne123", "[usunięte: sekret]"), encoding="utf-8")

    text = _export(script, tmp_path, monkeypatch, [start, first, _user(2, "dalej", origin=HUMAN)])

    assert "tajne123" not in text
    assert text.count("[usunięte: sekret]") == 1
    assert text.count("\n## ") == 3
    assert _export(script, tmp_path, monkeypatch, [start, first, _user(2, "dalej", origin=HUMAN)]) == text


def test_content_cannot_close_its_own_block(script: ModuleType, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Pilnuje, że wklejony kod z płotkami zostaje w całości w jednym bloku."""
    content = "popraw:\n```python\nx = 1\n```"
    text = _export(script, tmp_path, monkeypatch, [_user(0, SHAPE_COMMAND), _user(1, content, origin=HUMAN)])

    assert f"````text\n{content}\n````" in text


def test_starts_with_the_message_that_launched_the_chain(script: ModuleType, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Pierwszym wpisem jest wiadomość, która uruchomiła łańcuch, także gdy skill wywołał agent."""
    text = _export(
        script,
        tmp_path,
        monkeypatch,
        [
            _user(1, "inny temat", origin=HUMAN),
            _assistant(2, {"type": "text", "text": "ok"}),
            _user(3, "zacznij inicjatywę", origin=HUMAN),
            _assistant(4, {"type": "tool_use", "name": "Skill", "input": {"skill": "thesis-plan-shape"}}),
            _user(5, "tylko logowanie", origin=HUMAN),
        ],
    )

    assert "inny temat" not in text
    assert "zacznij inicjatywę" in text
    assert "tylko logowanie" in text
    assert text.count("Etap: shape.") == 2


def test_session_without_the_chain_has_no_entries(script: ModuleType, tmp_path: Path) -> None:
    """Sesja bez skilla łańcucha nie należy do żadnej inicjatywy, więc nie ma z niej wpisów."""
    transcript = tmp_path / "projects" / "projekt" / f"{SESSION}.jsonl"
    transcript.parent.mkdir(parents=True)
    transcript.write_text(json.dumps(_user(1, "inny temat", origin=HUMAN)), encoding="utf-8")

    assert script.read_entries(transcript) == []


def test_since_skips_earlier_messages(script: ModuleType, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Opcja `--since` rozdziela dwie inicjatywy prowadzone w jednej sesji."""
    records = [_user(0, SHAPE_COMMAND), _user(1, "inny temat", origin=HUMAN), _user(5, "pack nuxta", origin=HUMAN)]
    text = _export(script, tmp_path, monkeypatch, records, "--since", "2026-12-15T09:00:03+00:00")

    assert "inny temat" not in text
    assert "pack nuxta" in text


def test_unknown_session_is_an_error(script: ModuleType) -> None:
    """Pilnuje, że brak transkryptu zatrzymuje skrypt, zamiast dać pusty plik."""
    with pytest.raises(SystemExit, match="znalezione transkrypty: 0"):
        script.find_transcript("nie-ma-takiej")

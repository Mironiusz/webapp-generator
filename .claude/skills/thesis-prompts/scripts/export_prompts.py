"""Dopisuje do `PROMPTS.md` inicjatywy moje prompty z lokalnych transkryptów Claude Code."""

import argparse
import json
import os
import re
from collections.abc import Iterator
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any

TRANSCRIPTS_DIR = Path.home() / ".claude" / "projects"
SESSION_VARIABLE = "CLAUDE_CODE_SESSION_ID"
OUTPUT_NAME = "PROMPTS.md"

STAGES = {
    "thesis-plan-shape": "shape",
    "thesis-plan-prd": "PRD i plan",
    "thesis-plan-implement": "implementacja",
    "thesis-dod-review": "review",
}
"""Etap łańcucha, który zaczyna się od uruchomienia danego skilla."""

NO_MODEL = "brak odpowiedzi"

SYSTEM_REMINDER_PATTERN = re.compile(r"<system-reminder>.*?</system-reminder>", re.DOTALL)
COMMAND_NAME_PATTERN = re.compile(r"<command-name>/(thesis-[a-z-]+)</command-name>")
COMMAND_ARGUMENTS_PATTERN = re.compile(r"<command-args>(.*?)</command-args>", re.DOTALL)
ENTRY_HEADING_PATTERN = re.compile(r"^## (\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}\.\d{3}[+-]\d{2}:\d{2})$", re.MULTILINE)
BACKTICKS_PATTERN = re.compile(r"`+")


@dataclass
class Entry:
    """Jeden prompt razem z tym, kiedy, do jakiego modelu i na jakim etapie trafił. Brak etapu znaczy, że padł przed łańcuchem."""

    moment: datetime
    kind: str
    content: str
    session: str
    stage: str | None
    model: str = NO_MODEL


def main() -> None:
    """Zbiera prompty ze wskazanych sesji i dopisuje te, których nie ma jeszcze w pliku."""
    arguments = parse_arguments()
    directory: Path = arguments.directory

    if not directory.is_dir():
        raise SystemExit(f"Nie ma katalogu inicjatywy: {directory}")

    entries = [entry for session in arguments.sessions for entry in read_entries(find_transcript(session))]

    if arguments.since is not None:
        entries = [entry for entry in entries if entry.moment >= arguments.since]

    added = append_entries(directory / OUTPUT_NAME, directory.name, entries)
    print(f"{directory / OUTPUT_NAME}: dopisane wpisy: {len(added)}")

    for entry in added:
        print(f"- {format_moment(entry.moment)}, {entry.stage}, {entry.kind}")


def parse_arguments() -> argparse.Namespace:
    """Czyta argumenty, a gdy sesji nie podano, bierze bieżącą ze zmiennej ustawianej przez Claude Code."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path, help="katalog inicjatywy, np. plans/frontend_nuxt")
    parser.add_argument("--session", dest="sessions", action="append", help="pełny identyfikator sesji, można podać kilka razy")
    parser.add_argument("--since", type=parse_moment, help="pomija wcześniejsze wiadomości, np. 2026-12-15T09:00")
    arguments = parser.parse_args()

    if not arguments.sessions:
        current_session = os.environ.get(SESSION_VARIABLE)

        if not current_session:
            parser.error(f"podaj --session, bo zmienna {SESSION_VARIABLE} nie jest ustawiona")

        arguments.sessions = [current_session]

    return arguments


def parse_moment(value: str) -> datetime:
    """Czyta datę ISO. Data bez strefy jest czasem lokalnym."""
    return datetime.fromisoformat(value).astimezone()


def format_moment(moment: datetime) -> str:
    """Zapisuje chwilę w czasie lokalnym z dokładnością do milisekund, bo tak rozpoznaje się wpis."""
    return moment.astimezone().isoformat(sep=" ", timespec="milliseconds")


def find_transcript(session: str) -> Path:
    """Znajduje transkrypt sesji niezależnie od tego, w katalogu którego projektu leży."""
    matches = list(TRANSCRIPTS_DIR.glob(f"*/{session}.jsonl"))

    if len(matches) != 1:
        raise SystemExit(f"Sesja {session}: znalezione transkrypty: {len(matches)}, a powinien być jeden")

    return matches[0]


def read_entries(path: Path) -> list[Entry]:
    """
    Czyta z transkryptu prompty łańcucha w kolejności, w jakiej padły.

    Inicjatywa zaczyna się od pierwszego uruchomienia skilla łańcucha, więc od niego zaczynają się wpisy.
    Gdy skill uruchomił agent, pierwszym wpisem jest wiadomość, na którą odpowiadał.
    Model bierze się z pierwszej odpowiedzi po prompcie, bo sam prompt go nie zapisuje.
    """
    entries: list[Entry] = []
    waiting: list[Entry] = []
    stage: str | None = None

    for record in read_records(path):
        started_stage = read_started_stage(record)

        if started_stage and stage is None and record["type"] == "assistant" and entries:
            entries[-1].stage = started_stage

        stage = started_stage or stage
        model = read_model(record)

        if model:
            for entry in waiting:
                entry.model = model

            waiting.clear()

        prompt = read_prompt(record)

        if prompt is not None:
            kind, content = prompt
            entry = Entry(moment=datetime.fromisoformat(record["timestamp"]), kind=kind, content=content, session=path.stem[:8], stage=stage)
            entries.append(entry)
            waiting.append(entry)

    return [entry for entry in entries if entry.stage is not None]


def read_records(path: Path) -> Iterator[dict[str, Any]]:
    """Czyta kolejne rekordy głównej rozmowy, bez wątków subagentów."""
    with path.open(encoding="utf-8") as file:
        for line in file:
            record: dict[str, Any] = json.loads(line)

            if not record.get("isSidechain"):
                yield record


def read_prompt(record: dict[str, Any]) -> tuple[str, str] | None:
    """Zwraca rodzaj i treść promptu albo None, gdy rekord nie pochodzi ode mnie."""
    if record.get("type") == "attachment":
        return read_queued_message(record["attachment"])

    if record.get("type") != "user" or record.get("isMeta"):
        return None

    result = record.get("toolUseResult")

    if isinstance(result, dict) and "answers" in result:
        return "odpowiedź na pytania", format_answers(result)

    text = read_text(record["message"]["content"])
    command = COMMAND_NAME_PATTERN.search(text)

    if command:
        arguments = COMMAND_ARGUMENTS_PATTERN.search(text)
        return "wywołanie skilla", f"/{command.group(1)} {arguments.group(1) if arguments else ''}".strip()

    if is_human(record) and text:
        return "wiadomość", text

    return None


def read_queued_message(attachment: dict[str, Any]) -> tuple[str, str] | None:
    """Zwraca wiadomość wysłaną w trakcie pracy agenta albo None dla innego załącznika."""
    if attachment.get("type") != "queued_command" or not is_human(attachment):
        return None

    text = read_text(attachment["prompt"])

    return ("wiadomość w trakcie pracy", text) if text else None


def is_human(source: dict[str, Any]) -> bool:
    """Odróżnia to, co wpisał człowiek, od powiadomień i tekstów aplikacji."""
    return (source.get("origin") or {}).get("kind") == "human"


def read_text(content: str | list[dict[str, Any]]) -> str:
    """Skleja tekst wiadomości, oznacza miejsca obrazów i wycina dopiski systemowe."""
    if isinstance(content, str):
        text = content
    else:
        parts = ["[obraz]" if block.get("type") == "image" else block.get("text", "") for block in content]
        text = "\n".join(part for part in parts if part)

    return SYSTEM_REMINDER_PATTERN.sub("", text).strip()


def format_answers(result: dict[str, Any]) -> str:
    """Zapisuje pytania agenta razem z moimi odpowiedziami i notatkami, bo sama odpowiedź jest bez nich niezrozumiała."""
    annotations = result.get("annotations") or {}
    parts = []

    for question, answer in result["answers"].items():
        lines = [f"Pytanie: {question}", f"Odpowiedź: {answer}"]
        notes = (annotations.get(question) or {}).get("notes")

        if notes:
            lines.append(f"Notatka: {notes}")

        parts.append("\n".join(lines))

    return "\n\n".join(parts)


def read_started_stage(record: dict[str, Any]) -> str | None:
    """Zwraca etap, jeśli rekord uruchamia skill łańcucha, z mojego polecenia albo przez agenta."""
    if record.get("type") == "user" and not record.get("isMeta"):
        command = COMMAND_NAME_PATTERN.search(read_text(record["message"]["content"]))
        return STAGES.get(command.group(1)) if command else None

    if record.get("type") == "assistant":
        for block in record["message"]["content"]:
            if block.get("type") == "tool_use" and block.get("name") == "Skill":
                return STAGES.get(block["input"].get("skill", ""))

    return None


def read_model(record: dict[str, Any]) -> str | None:
    """Zwraca model, który odpowiedział, z pominięciem komunikatów wstawianych przez aplikację."""
    if record.get("type") != "assistant":
        return None

    model: str = record["message"]["model"]

    return None if model == "<synthetic>" else model


def append_entries(path: Path, initiative: str, entries: list[Entry]) -> list[Entry]:
    """Dopisuje na końcu pliku brakujące wpisy i zwraca je. Istniejących nie zmienia, także po redakcji treści."""
    text = path.read_text(encoding="utf-8") if path.exists() else render_header(initiative)
    known = set(ENTRY_HEADING_PATTERN.findall(text))
    added: list[Entry] = []

    for entry in sorted(entries, key=lambda entry: entry.moment):
        heading = format_moment(entry.moment)

        if heading not in known:
            known.add(heading)
            added.append(entry)

    if added:
        path.write_text("\n".join([text.rstrip("\n") + "\n", *(render_entry(entry) for entry in added)]), encoding="utf-8", newline="\n")

    return added


def render_header(initiative: str) -> str:
    """Zwraca początek pliku z wyjaśnieniem, co w nim jest."""
    return f"# Prompty: {initiative}\n\nMoje prompty do agenta z łańcucha tej inicjatywy, zapisane dosłownie z transkryptów Claude Code skillem `thesis-prompts`. Czas jest lokalny.\n"


def render_entry(entry: Entry) -> str:
    """Zwraca wpis z treścią w bloku, którego treść nie może zamknąć przed końcem."""
    longest_run = max((len(run) for run in BACKTICKS_PATTERN.findall(entry.content)), default=0)
    fence = "`" * max(3, longest_run + 1)
    details = f"Etap: {entry.stage}. Rodzaj: {entry.kind}. Model: {entry.model}. Sesja: {entry.session}."

    return f"## {format_moment(entry.moment)}\n\n{details}\n\n{fence}text\n{entry.content}\n{fence}\n"


if __name__ == "__main__":
    main()

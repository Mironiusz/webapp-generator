from __future__ import annotations

import socket
from collections.abc import Callable
from pathlib import Path
from typing import Any

import pytest

from generator.cli.wizard import Wizard, WizardAnswers
from generator.registry.schema import Manifest, TemplatePack
from tests.cli.helpers import ENTER, type_into_wizard

PROJECT_NAME = "my-project"


@pytest.fixture
def free_ports() -> dict[str, int]:
    """
    Zwraca różne wolne porty: po jednym dla każdej części projektu i jeden zapasowy pod kluczem other.
    Porty przydziela system, bo stałe porty, np. 3000 i 8000, mogą być zajęte przez serwery deweloperskie.
    """
    sockets = {name: socket.socket() for name in ("frontend", "backend", "database", "other")}
    for port_socket in sockets.values():
        port_socket.bind(("0.0.0.0", 0))
    ports = {name: port_socket.getsockname()[1] for name, port_socket in sockets.items()}
    for port_socket in sockets.values():
        port_socket.close()

    return ports


@pytest.fixture
def create_wizard(frontend_manifest_data: dict[str, Any], backend_db_manifest_data: dict[str, Any], free_ports: dict[str, int], tmp_path: Path, monkeypatch) -> Callable[..., Wizard]:
    """
    Zwraca funkcję, która tworzy kreator z trzema packami i podaną zgodą na niepusty katalog projektu.
    Pack frontendu stoi między packami backend-db, więc wybór pierwszej albo drugiej pozycji sprawdza też, czy kreator pokazuje tylko packi właściwego typu.
    Drugi pack backend-db nie ma bazy danych jako osobnej części. Porty domyślne w manifestach to free_ports.
    Packi powstają dopiero w wywołaniu, żeby test mógł wcześniej zmienić dane manifestów.
    Katalogiem bieżącym jest tmp_path, bo kreator zapisuje w nim plik konfiguracyjny.
    """
    monkeypatch.chdir(tmp_path)

    def create(force: bool = False) -> Wizard:
        """Tworzy kreator z packami zbudowanymi z aktualnych danych manifestów."""
        manifests_data = {
            "test_backend_db": {**backend_db_manifest_data, "ports": {"backend": free_ports["backend"], "database": free_ports["database"]}},
            "test_frontend": {**frontend_manifest_data, "ports": {"frontend": free_ports["frontend"]}},
            "test_backend": {**backend_db_manifest_data, "ports": {"backend": free_ports["backend"]}, "required_envs": {"backend": ["AUTH__SECRET_KEY"]}},
        }
        return Wizard({name: TemplatePack(name=name, path=tmp_path / name, manifest=Manifest.model_validate(data)) for name, data in manifests_data.items()}, force)

    return create


@pytest.fixture
def run_wizard(create_wizard: Callable[..., Wizard]) -> Callable[..., WizardAnswers]:
    """Zwraca funkcję, która przechodzi przez kreator z klawiszami z wizard_keys i zwraca odpowiedzi."""

    def run(wizard_keys: dict[str, str], force: bool = False) -> WizardAnswers:
        """Podaje kreatorowi klawisze dla kolejnych pytań. Nieprzewidziane pytanie kończy test błędem, bo KeyboardInterrupt przerwałby cały pytest."""
        try:
            return type_into_wizard(create_wizard(force), "".join(wizard_keys.values()))
        except KeyboardInterrupt:
            pytest.fail("Wizard asked more questions than the test answered")

    return run


@pytest.fixture
def wizard_keys(output_dir: Path) -> dict[str, str]:
    """
    Zwraca klawisze dla kolejnych pytań kreatora, w kolejności pytań: pierwszy pack z listy, porty domyślne i sekrety do wylosowania.
    Pytania consent i overwrite są puste, bo kreator zadaje je tylko wtedy, gdy istnieje niepusty katalog projektu albo plik konfiguracyjny.
    """
    return {
        "name": PROJECT_NAME + ENTER,
        "output_dir": str(output_dir) + ENTER,
        "consent": "",
        "frontend": ENTER,
        "backend": ENTER,
        "frontend_port": ENTER,
        "backend_port": ENTER,
        "database_port": ENTER,
        "frontend_secret": ENTER,
        "backend_secret": ENTER,
        "database_secret": ENTER,
        "overwrite": "",
    }


@pytest.fixture
def default_answers_data(output_dir: Path, free_ports: dict[str, int]) -> dict[str, Any]:
    """Zwraca dane konfiguracji, którą daje kreator po odpowiedziach z wizard_keys."""
    return {
        "version": 1,
        "project": {"name": PROJECT_NAME, "output_dir": str(output_dir)},
        "frontend": "test_frontend",
        "backend": "test_backend_db",
        "ports": {part: free_ports[part] for part in ("frontend", "backend", "database")},
        "envs": {},
    }


@pytest.fixture
def saved_config_path(tmp_path: Path) -> Path:
    """Zwraca ścieżkę, pod którą kreator zapisuje odpowiedzi jako plik konfiguracyjny."""
    return tmp_path / f"{PROJECT_NAME}.yaml"


@pytest.fixture
def previous_project_file(output_dir: Path) -> Path:
    """Tworzy niepusty katalog projektu, jaki zostaje po poprzedniej generacji, i zwraca ścieżkę pliku, który w nim leży."""
    project_dir = output_dir / PROJECT_NAME
    project_dir.mkdir()
    file = project_dir / "README.md"
    file.write_text("previous project", encoding="utf-8")
    return file


@pytest.fixture
def shown_messages(monkeypatch) -> list[str]:
    """Zwraca listę, do której trafiają komunikaty pokazane przez kreator poza pytaniami."""
    messages: list[str] = []

    def record(message: str, **_options: Any) -> None:
        """Zapisuje komunikat zamiast wypisywać go w konsoli."""
        messages.append(message)

    monkeypatch.setattr("questionary.print", record)
    return messages

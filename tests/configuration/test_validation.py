import errno
import os
import socket
from pathlib import Path
from unittest.mock import Mock

import pytest

from generator.common.errors import InvalidConfigurationError
from generator.configuration.schema import NormalizedConfig
from generator.configuration.validation import Validator
from tests.configuration.helpers import set_field, validate_config


@pytest.mark.parametrize("target_dir_state", ["empty_target_dir", "target_dir_with_other_files", "empty_project_dir"])
def test_run_validation_passes_for_valid_config(normalized_config_data, tmp_path, target_dir_state):
    """
    Sprawdza, czy konfiguracja z wolnymi portami, istniejącym katalogiem docelowym i wolnym katalogiem projektu przechodzi walidację (arch 6.6, 10.3, spec 5).
    Parametryzacja: pusty katalog docelowy, katalog docelowy z innymi plikami, istniejący pusty katalog projektu.
    """
    if target_dir_state == "target_dir_with_other_files":
        (tmp_path / "notes.txt").write_text("notes", encoding="utf-8")
        (tmp_path / "other_project").mkdir()
    elif target_dir_state == "empty_project_dir":
        (tmp_path / normalized_config_data["project"]["name"]).mkdir()

    Validator(NormalizedConfig.model_validate(normalized_config_data), force=False).run_validation()


def test_run_validation_raises_on_port_conflict(normalized_config_data):
    """Sprawdza, czy ten sam port hosta dla dwóch części kończy się błędem InvalidConfigurationError z tym portem w komunikacie (KA-NEG-03, arch 10.6)."""
    ports = normalized_config_data["ports"]
    ports["backend"] = ports["frontend"]

    with pytest.raises(InvalidConfigurationError) as pr:
        validate_config(normalized_config_data)

    assert str(ports["frontend"]) in pr.value.reason


@pytest.mark.parametrize("target_kind", ["missing", "file"])
def test_run_validation_raises_on_missing_target_dir(normalized_config_data, tmp_path, target_kind):
    """
    Sprawdza, czy katalog docelowy, który nie istnieje, kończy się błędem InvalidConfigurationError (KA-NEG-05).
    Parametryzacja: nieistniejąca ścieżka, ścieżka do pliku.
    """
    target_dir = tmp_path / "target_dir"
    if target_kind == "file":
        target_dir.write_text("", encoding="utf-8")
    set_field(normalized_config_data, "project.output_dir", str(target_dir))

    with pytest.raises(InvalidConfigurationError):
        validate_config(normalized_config_data)


@pytest.mark.parametrize(("entry_name", "is_dir"), [("README.md", False), (".git", True), ("src", True)])
def test_run_validation_raises_on_not_empty_project_dir(normalized_config_data, tmp_path, entry_name, is_dir):
    """
    Sprawdza, czy istniejący, niepusty katalog projektu kończy się błędem InvalidConfigurationError (KA-NEG-05, arch 10.3).
    Parametryzacja: zwykły plik, sam ukryty katalog .git, pusty podkatalog.
    """
    project_dir = tmp_path / normalized_config_data["project"]["name"]
    project_dir.mkdir()
    if is_dir:
        (project_dir / entry_name).mkdir()
    else:
        (project_dir / entry_name).write_text("", encoding="utf-8")

    with pytest.raises(InvalidConfigurationError):
        validate_config(normalized_config_data)


def test_run_validation_does_not_change_target_dir(normalized_config_data, tmp_path):
    """Sprawdza, czy po walidacji katalog docelowy ma tę samą zawartość co przed nią, czyli czy sprawdzenie zapisu sprząta po sobie (arch 2.17, 2.19)."""
    (tmp_path / "notes.txt").write_text("notes", encoding="utf-8")
    entries_before = sorted(tmp_path.rglob("*"))

    validate_config(normalized_config_data)

    assert sorted(tmp_path.rglob("*")) == entries_before


@pytest.mark.parametrize("host", ["0.0.0.0", "127.0.0.1"])
def test_run_validation_raises_on_occupied_port(normalized_config_data, host):
    """
    Sprawdza, czy port hosta używany przez inny proces kończy się błędem InvalidConfigurationError z tym portem w komunikacie (KA-NEG-03, arch 10.6).
    Parametryzacja: socket nasłuchujący na wszystkich adresach, socket nasłuchujący tylko na 127.0.0.1.
    """
    port = normalized_config_data["ports"]["backend"]

    with socket.socket() as other_process_socket:
        other_process_socket.bind((host, port))
        other_process_socket.listen()

        with pytest.raises(InvalidConfigurationError) as pr:
            validate_config(normalized_config_data)

    assert str(port) in pr.value.reason


def test_run_validation_raises_on_not_writeable_target_dir(normalized_config_data, monkeypatch):
    """
    Sprawdza, czy katalog docelowy bez prawa zapisu kończy się błędem InvalidConfigurationError (KA-NEG-05).
    Na Windowsie chmod nie odbiera prawa zapisu do katalogu, więc brak uprawnień trzeba zasymulować błędem OSError przy próbie zapisu.
    """
    monkeypatch.setattr(os, "mkdir", Mock(side_effect=OSError(errno.EROFS, "Read-only file system")))

    with pytest.raises(InvalidConfigurationError):
        validate_config(normalized_config_data)


def test_run_validation_raises_when_project_path_is_file(normalized_config_data, tmp_path):
    """Sprawdza, czy plik o nazwie projektu w katalogu docelowym kończy się błędem InvalidConfigurationError, zamiast wywalić generację dopiero przy finalizacji."""
    (tmp_path / normalized_config_data["project"]["name"]).write_text("", encoding="utf-8")

    with pytest.raises(InvalidConfigurationError):
        validate_config(normalized_config_data)


def test_run_validation_raises_on_not_readable_project_dir(normalized_config_data, tmp_path, monkeypatch):
    """
    Sprawdza, czy katalog projektu, którego nie da się odczytać, np. utworzony przez kontener jako root, kończy się błędem InvalidConfigurationError, a nie surowym PermissionError.
    Na Windowsie chmod nie odbiera prawa odczytu katalogu, więc brak uprawnień trzeba zasymulować błędem PermissionError przy odczycie jego zawartości.
    """
    (tmp_path / normalized_config_data["project"]["name"]).mkdir()
    monkeypatch.setattr(Path, "iterdir", Mock(side_effect=PermissionError(errno.EACCES, "Permission denied")))

    with pytest.raises(InvalidConfigurationError):
        validate_config(normalized_config_data)


def test_run_validation_passes_on_system_without_ipv6(normalized_config_data, monkeypatch):
    """Sprawdza, czy system z wyłączonym IPv6 nie blokuje sprawdzania portów, a wolny port na IPv4 przechodzi walidację."""
    create_socket = socket.socket

    def create_socket_without_ipv6(family=socket.AF_INET, *args, **kwargs):
        """Tworzy socket tak jak system bez IPv6, czyli odrzuca rodzinę adresów AF_INET6."""
        if family == socket.AF_INET6:
            raise OSError(errno.EAFNOSUPPORT, "Address family not supported by protocol")
        return create_socket(family, *args, **kwargs)

    monkeypatch.setattr(socket, "socket", create_socket_without_ipv6)

    validate_config(normalized_config_data)

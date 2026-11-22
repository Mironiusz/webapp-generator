import logging

import pytest
import yaml

from generator.common.errors import InvalidConfigFileError
from generator.configuration.loader import Loader
from generator.configuration.schema import ConfigFile
from tests.configuration.helpers import set_field, write_config_file

POLISH_DIR_NAME = "zażółć gęślą jaźń"


def test_get_config_returns_config_file_for_valid_file(config_data, ports_data, envs_data, config_path):
    """Sprawdza, czy get_config() dla poprawnego pliku zwraca ConfigFile z danymi z pliku, bez interakcji z użytkownikiem (KA-GEN-03)."""
    config = {**config_data, "ports": ports_data, "envs": envs_data}
    write_config_file(config_path, config)

    config_file = Loader(config_path).get_config()

    assert config_file == ConfigFile.model_validate(config)


@pytest.mark.parametrize("file_content", ["", "# konfiguracja\n", "- frontend_nuxt\n- backend_fastapi_sqlite\n"])
def test_get_config_raises_for_document_without_mapping(config_path, file_content):
    """
    Sprawdza, czy plik, którego dokument YAML nie jest mapą, kończy się błędem InvalidConfigFileError (KA-NEG-04, arch 10.2).
    Parametryzacja: pusty plik, plik z samymi komentarzami, lista.
    """
    config_path.write_text(file_content, encoding="utf-8")

    with pytest.raises(InvalidConfigFileError):
        Loader(config_path).get_config()


@pytest.mark.parametrize("file_content", ['version: 1\nproject:\n  name: "demo\n', "version: 1\nproject:\n\tname: demo\n"])
def test_get_config_raises_for_invalid_yaml(config_path, file_content):
    """
    Sprawdza, czy plik z błędem składni YAML kończy się błędem InvalidConfigFileError z linią błędu w komunikacie (arch 10.2).
    Parametryzacja: niezamknięty cudzysłów, tabulator we wcięciu.
    """
    config_path.write_text(file_content, encoding="utf-8")

    with pytest.raises(InvalidConfigFileError) as pr:
        Loader(config_path).get_config()

    assert "line " in pr.value.reason


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("project.name", "My App"),
        ("ports.backend", 0),
        ("envs.backend.AUTH__SECRET_KEY", "too_short"),
    ],
)
def test_get_config_raises_with_location_of_invalid_field(config_data, ports_data, envs_data, config_path, field, value):
    """
    Sprawdza, czy błąd InvalidConfigFileError dla pliku niezgodnego ze schematem wskazuje złe pole, żeby było wiadomo, co zmienić (arch 10.2).
    Parametryzacja: project.name, ports.backend, envs.backend.AUTH__SECRET_KEY.
    """
    config = {**config_data, "ports": ports_data, "envs": envs_data}
    set_field(config, field, value)
    write_config_file(config_path, config)

    with pytest.raises(InvalidConfigFileError) as pr:
        Loader(config_path).get_config()

    assert field in pr.value.reason


def test_get_config_reports_all_invalid_fields_at_once(config_data, ports_data, envs_data, config_path):
    """Sprawdza, czy plik z kilkoma złymi polami kończy się jednym błędem InvalidConfigFileError, który wskazuje wszystkie złe pola, bo plik jest sprawdzany jako całość (arch 10.2)."""
    invalid_fields = {"project.name": "My App", "ports.backend": 0, "envs.backend.DJANGO_SECRET_KEY": "too_short"}
    config = {**config_data, "ports": ports_data, "envs": envs_data}
    for field, value in invalid_fields.items():
        set_field(config, field, value)
    write_config_file(config_path, config)

    with pytest.raises(InvalidConfigFileError) as pr:
        Loader(config_path).get_config()

    assert [field for field in invalid_fields if field not in pr.value.reason] == []


@pytest.mark.parametrize("path_kind", ["missing_file", "directory"])
def test_get_config_raises_for_path_not_pointing_to_file(config_path, path_kind):
    """
    Sprawdza, czy ścieżka, pod którą nie ma pliku konfiguracyjnego, kończy się błędem InvalidConfigFileError ze ścieżką w komunikacie.
    Parametryzacja: nieistniejący plik, katalog.
    """
    if path_kind == "directory":
        config_path.mkdir()

    with pytest.raises(InvalidConfigFileError) as pr:
        Loader(config_path).get_config()

    assert str(config_path) in str(pr.value)


def test_get_config_accepts_file_with_utf8_bom(config_data, config_path):
    """Sprawdza, czy plik zapisany w UTF-8 z BOM, np. przez Notatnik, wczytuje się tak samo jak plik bez BOM."""
    write_config_file(config_path, config_data, encoding="utf-8-sig")

    config_file = Loader(config_path).get_config()

    assert config_file == ConfigFile.model_validate(config_data)


def test_get_config_loads_output_dir_with_polish_characters(config_data, config_path, tmp_path):
    """Sprawdza, czy katalog docelowy z polskimi znakami w ścieżce, np. w katalogu użytkownika, wczytuje się bez zmian z pliku UTF-8."""
    output_dir = tmp_path / POLISH_DIR_NAME
    set_field(config_data, "project.output_dir", str(output_dir))
    write_config_file(config_path, config_data)

    config_file = Loader(config_path).get_config()

    assert config_file.project.output_dir == output_dir


def test_get_config_raises_for_non_utf8_file(config_data, config_path, tmp_path):
    """Sprawdza, czy plik zapisany w cp1250 z polskimi znakami w ścieżce katalogu docelowego kończy się błędem InvalidConfigFileError."""
    set_field(config_data, "project.output_dir", str(tmp_path / POLISH_DIR_NAME))
    write_config_file(config_path, config_data, encoding="cp1250")

    with pytest.raises(InvalidConfigFileError):
        Loader(config_path).get_config()


@pytest.mark.parametrize("output_dir", [r"C:\temp", r"C:\Users\rafal"])
def test_get_config_raises_for_windows_path_in_double_quotes(config_data, config_path, output_dir):
    """
    Sprawdza, czy ścieżka Windows z backslashami zapisana w podwójnych cudzysłowach kończy się błędem InvalidConfigFileError, a nie wczytaniem innej ścieżki.
    W podwójnych cudzysłowach YAML traktuje backslash jako początek sekwencji, np. backslash i t daje tabulator.
    Parametryzacja: ścieżka, w której YAML po cichu wstawia tabulator, ścieżka z niepoprawną sekwencją unicode.
    """
    set_field(config_data, "project.output_dir", "OUTPUT_DIR_PLACEHOLDER")
    config_text = yaml.safe_dump(config_data, sort_keys=False).replace("OUTPUT_DIR_PLACEHOLDER", f'"{output_dir}"')
    config_path.write_text(config_text, encoding="utf-8")

    with pytest.raises(InvalidConfigFileError):
        Loader(config_path).get_config()


def test_get_config_does_not_log_secret_values(config_data, envs_data, config_path, caplog):
    """Sprawdza, czy log DEBUG z wczytaną konfiguracją nie zawiera wartości sekretów z sekcji envs, bo logi trafiają też do pliku."""
    caplog.set_level(logging.DEBUG)
    write_config_file(config_path, {**config_data, "envs": envs_data})
    secrets = {name: value for part_envs in envs_data.values() for name, value in part_envs.items()}

    Loader(config_path).get_config()

    assert [name for name in secrets if name not in caplog.text] == []
    assert [value for value in secrets.values() if value in caplog.text] == []

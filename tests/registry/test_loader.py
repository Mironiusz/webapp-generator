import pytest
import yaml
from pydantic import ValidationError

from generator.common.errors import InvalidTemplatePackError
from generator.registry.loader import Loader
from generator.registry.schema import Manifest


def test_get_manifest_returns_manifest_for_valid_file(backend_db_manifest_data, manifest_path):
    """Sprawdza, czy get_manifest() dla poprawnego pliku zwraca Manifest ze wszystkimi danymi z pliku, w tym z opcjonalną sekcją database (arch 13.4)."""
    manifest_path.write_text(yaml.safe_dump(backend_db_manifest_data, sort_keys=False, allow_unicode=True), encoding="utf-8")
    correct_manifest = Manifest.model_validate(backend_db_manifest_data)

    loader = Loader()
    manifest = loader.get_manifest(manifest_path)

    assert manifest == correct_manifest


def test_get_manifest_raises_for_empty_file(manifest_path):
    """Sprawdza, czy pusty manifest kończy się błędem InvalidTemplatePackError z nazwą katalogu packa (arch 13.7.1)."""
    manifest_path.touch()

    loader = Loader()
    with pytest.raises(InvalidTemplatePackError) as pr:
        loader.get_manifest(manifest_path)
    assert pr.value.pack_name == "pack_a"
    assert isinstance(pr.value.__cause__, ValidationError)


def test_get_manifest_raises_for_invalid_yaml(manifest_path):
    """Sprawdza, czy manifest z błędem składni YAML, np. niezamkniętym cudzysłowem, kończy się błędem InvalidTemplatePackError z nazwą katalogu packa (arch 13.7.1)."""
    manifest_path.write_text('type: "wrong', encoding="utf-8")

    loader = Loader()
    with pytest.raises(InvalidTemplatePackError) as pr:
        loader.get_manifest(manifest_path)
    assert pr.value.pack_name == "pack_a"
    assert isinstance(pr.value.__cause__, yaml.YAMLError)


def test_get_manifest_raises_for_non_utf8_file(frontend_manifest_data, manifest_path):
    """Sprawdza, czy manifest zapisany w cp1250 z polskimi znakami w name kończy się błędem InvalidTemplatePackError z nazwą katalogu packa."""
    manifest_data = {**frontend_manifest_data, "name": "Zażółć gęślą jaźń"}
    manifest_path.write_text(yaml.safe_dump(manifest_data, sort_keys=False, allow_unicode=True), encoding="cp1250")

    loader = Loader()
    with pytest.raises(InvalidTemplatePackError) as pr:
        loader.get_manifest(manifest_path)
    assert pr.value.pack_name == "pack_a"
    assert isinstance(pr.value.__cause__, UnicodeDecodeError)


@pytest.mark.parametrize("version_field", ["version", "framework.version", "language.version", "database.version"])
def test_get_manifest_raises_for_unquoted_numeric_version(backend_db_manifest_data, manifest_path, version_field):
    """
    Sprawdza, czy wersja zapisana w manifeście bez cudzysłowów kończy się błędem InvalidTemplatePackError, a nie cichym wczytaniem liczby.
    Parametryzacja: version, framework.version, language.version, database.version, np. 3.10, które YAML wczytałby jako 3.1.
    """
    *parent_keys, version_key = version_field.split(".")
    section = backend_db_manifest_data
    for parent_key in parent_keys:
        section = section[parent_key]
    section[version_key] = "VERSION_PLACEHOLDER"
    manifest_content = yaml.safe_dump(backend_db_manifest_data, sort_keys=False, allow_unicode=True).replace("VERSION_PLACEHOLDER", "3.10")
    manifest_path.write_text(manifest_content, encoding="utf-8")

    loader = Loader()
    with pytest.raises(InvalidTemplatePackError) as pr:
        loader.get_manifest(manifest_path)
    assert pr.value.pack_name == "pack_a"
    assert isinstance(pr.value.__cause__, ValidationError)
    assert version_field in pr.value.reason

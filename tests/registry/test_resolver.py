import logging
import shutil
from pathlib import Path

import pytest

from generator.common.errors import InvalidTemplatePackError
from generator.registry.resolver import Resolver


def test_get_pack_dirs_returns_dirs_with_manifest(tmp_template_packs):
    """Sprawdza, czy get_pack_dirs() zwraca słownik nazwa katalogu -> katalog packa dla każdego katalogu z manifestem."""
    pack_names = ["pack_a", "pack_b"]
    for pack_name in pack_names:
        pack_dir = tmp_template_packs / pack_name
        pack_dir.mkdir()
        (pack_dir / "manifest.yaml").touch()

    resolver = Resolver()

    assert resolver.get_pack_dirs() == {pack_name: tmp_template_packs / pack_name for pack_name in pack_names}


def test_get_pack_dirs_skips_entries_without_manifest(tmp_template_packs, caplog):
    """Sprawdza, czy get_pack_dirs() pomija z ostrzeżeniem katalog bez manifest.yaml, a luźny plik w katalogu packów bez ostrzeżenia."""
    pack_dir = tmp_template_packs / "pack_a"
    pack_dir.mkdir()
    (pack_dir / "manifest.yaml").touch()

    pack_dir = tmp_template_packs / "pack_b"
    pack_dir.mkdir()

    (tmp_template_packs / "random_file.txt").touch()

    resolver = Resolver()
    pack_dirs = resolver.get_pack_dirs()

    assert "pack_b" not in pack_dirs
    assert "random_file.txt" not in pack_dirs
    assert "pack_b is not a valid template pack. manifest.yaml missing." in caplog.text
    assert len([record for record in caplog.records if record.levelno == logging.WARNING]) == 1


def test_get_template_packs_returns_template_pack_for_valid_pack(fake_template_packs):
    """Sprawdza, czy get_template_packs() dla poprawnego packa zwraca TemplatePack z nazwą katalogu, ścieżką do katalogu template i wczytanym manifestem."""
    correct_path_name = "test_backend"
    correct_path = Path("test_backend/template")
    resolver = Resolver()
    template_packs = resolver.get_template_packs()

    assert correct_path_name in template_packs
    correct_pack = template_packs[correct_path_name]
    assert correct_pack.name == correct_path_name
    assert correct_pack.path == fake_template_packs / correct_path
    assert correct_pack.manifest.name == "Test Backend Correct"


@pytest.mark.parametrize("missing_dir", ["template", "contributions"])
def test_get_template_packs_raises_on_pack_without_template_or_contributions_dir(frontend_manifest_data, pack_factory, tmp_template_packs, missing_dir):
    """
    Sprawdza, czy pack z manifestem, ale bez katalogu template albo contributions, przerywa tworzenie rejestru błędem InvalidTemplatePackError z nazwą packa (arch 13.2, 13.7.1).
    Parametryzacja: brak katalogu template, brak katalogu contributions.
    Obok leży poprawny pack, bo niepoprawny pack przerywa tworzenie rejestru także wtedy, gdy pozostałe są poprawne.
    """
    for pack_name in ["pack_valid", "pack_without_dir"]:
        pack_factory(pack_name, frontend_manifest_data)
    shutil.rmtree(tmp_template_packs / "pack_without_dir" / missing_dir)

    resolver = Resolver()

    with pytest.raises(InvalidTemplatePackError) as exc_info:
        resolver.get_template_packs()
    assert exc_info.value.pack_name == "pack_without_dir"
    assert missing_dir in exc_info.value.reason


def test_get_template_packs_raises_on_pack_without_compose_contribution(frontend_manifest_data, pack_factory, tmp_template_packs):
    """
    Sprawdza, czy pack bez contributions/docker-compose.yml przerywa tworzenie rejestru błędem InvalidTemplatePackError z nazwą packa (arch 13.7.1, 13.7.2).
    Obok leży poprawny pack, bo niepoprawny pack przerywa tworzenie rejestru także wtedy, gdy pozostałe są poprawne.
    """
    for pack_name in ["pack_valid", "pack_without_compose"]:
        pack_factory(pack_name, frontend_manifest_data)
    (tmp_template_packs / "pack_without_compose" / "contributions" / "docker-compose.yml").unlink()

    resolver = Resolver()

    with pytest.raises(InvalidTemplatePackError) as exc_info:
        resolver.get_template_packs()
    assert exc_info.value.pack_name == "pack_without_compose"
    assert "docker-compose.yml" in exc_info.value.reason


@pytest.mark.parametrize("missing_part", ["backend", "database"])
def test_get_template_packs_raises_on_pack_with_missing_part_dir(backend_db_manifest_data, pack_factory, tmp_template_packs, missing_part):
    """
    Sprawdza, czy pack, którego manifest deklaruje port części bez jej katalogu w template, przerywa tworzenie rejestru błędem InvalidTemplatePackError z nazwą packa (arch 13.4, 13.7.1).
    Parametryzacja: pack backend-db bez katalogu backend, pack backend-db bez katalogu database.
    Obok leży poprawny pack, bo niepoprawny pack przerywa tworzenie rejestru także wtedy, gdy pozostałe są poprawne.
    """
    for pack_name in ["pack_valid", "pack_without_part_dir"]:
        pack_factory(pack_name, backend_db_manifest_data)
    (tmp_template_packs / "pack_without_part_dir" / "template" / missing_part).rmdir()

    resolver = Resolver()

    with pytest.raises(InvalidTemplatePackError) as exc_info:
        resolver.get_template_packs()
    assert exc_info.value.pack_name == "pack_without_part_dir"
    assert missing_part in exc_info.value.reason


def test_get_template_packs_raises_on_invalid_manifest(
    backend_db_manifest_data,
    pack_factory,
):
    """
    Sprawdza, czy niepoprawny manifest przerywa tworzenie rejestru błędem InvalidTemplatePackError z nazwą packa.
    """
    backend_db_manifest_data["wrong"] = "wrong data"
    pack_factory("pack_a", backend_db_manifest_data)

    resolver = Resolver()

    with pytest.raises(InvalidTemplatePackError) as pr:
        resolver.get_template_packs()
    assert pr.value.pack_name == "pack_a"
    assert "wrong" in pr.value.reason


@pytest.mark.parametrize(
    ("manifest_fixture", "manifest_overrides"),
    [
        ("frontend_manifest_data", {}),
        ("frontend_manifest_data", {"required_envs": {}}),
        ("backend_db_manifest_data", {}),
        ("backend_db_manifest_data", {"ports": {"backend": 8000}, "required_envs": {"backend": ["DJANGO_SECRET_KEY"]}}),
    ],
)
def test_get_template_packs_loads_packs_following_part_owner_rules(request, pack_factory, caplog, manifest_fixture, manifest_overrides):
    """
    Sprawdza, czy get_template_packs() wczytuje bez ostrzeżeń packi zgodne z regułami właściciela części (arch 13.2, 13.4).
    Parametryzacja: frontend z required_envs, frontend z pustym required_envs, backend-db z portem database, backend-db z sekcją database bez portu database.
    """
    manifest_data = {**request.getfixturevalue(manifest_fixture), **manifest_overrides}
    pack_factory("pack_a", manifest_data)

    resolver = Resolver()
    template_packs = resolver.get_template_packs()

    assert "pack_a" in template_packs
    assert not [record for record in caplog.records if record.levelno >= logging.WARNING]


@pytest.mark.parametrize(
    ("manifest_fixture", "manifest_overrides", "wrong_part"),
    [
        ("frontend_manifest_data", {"ports": {"frontend": 3000, "backend": 8000}}, "backend"),
        ("frontend_manifest_data", {"ports": {"frontend": 3000, "database": 5432}}, "database"),
        ("backend_db_manifest_data", {"ports": {"backend": 8000, "database": 5432, "frontend": 3000}}, "frontend"),
    ],
)
def test_get_template_packs_raises_on_pack_declaring_port_of_not_owned_part(request, pack_factory, manifest_fixture, manifest_overrides, wrong_part):
    """
    Sprawdza, czy pack deklarujący port cudzej części przerywa tworzenie rejestru błędem InvalidTemplatePackError z nazwą packa (arch 13.4, 13.7.1).
    Parametryzacja: pack frontendu z portem backend, pack frontendu z portem database, pack backend-db z portem frontend.
    Pack ma katalogi wszystkich zadeklarowanych części, żeby błąd wynikał z reguł właściciela części, a nie z braku katalogu części.
    """
    manifest_data = {**request.getfixturevalue(manifest_fixture), **manifest_overrides}
    pack_factory("pack_a", manifest_data)

    resolver = Resolver()
    with pytest.raises(InvalidTemplatePackError) as pr:
        resolver.get_template_packs()
    assert pr.value.pack_name == "pack_a"
    assert wrong_part in pr.value.reason


@pytest.mark.parametrize(
    ("manifest_fixture", "manifest_overrides", "missing_part"),
    [
        ("frontend_manifest_data", {"ports": {}, "required_envs": {}}, "frontend"),
        ("backend_db_manifest_data", {"ports": {"database": 5432}, "required_envs": {"database": ["POSTGRES_PASSWORD"]}}, "backend"),
    ],
)
def test_get_template_packs_raises_on_pack_without_main_part_port(request, pack_factory, manifest_fixture, manifest_overrides, missing_part):
    """
    Sprawdza, czy pack bez portu swojej głównej części przerywa tworzenie rejestru błędem InvalidTemplatePackError z nazwą packa (arch 13.4, 13.7.1).
    Parametryzacja: pack frontendu bez portu frontend, pack backend-db bez portu backend.
    """
    manifest_data = {**request.getfixturevalue(manifest_fixture), **manifest_overrides}
    pack_factory("pack_a", manifest_data)

    resolver = Resolver()
    with pytest.raises(InvalidTemplatePackError) as pr:
        resolver.get_template_packs()
    assert pr.value.pack_name == "pack_a"
    assert missing_part in pr.value.reason


@pytest.mark.parametrize(
    ("manifest_fixture", "manifest_overrides", "wrong_part"),
    [
        ("frontend_manifest_data", {"required_envs": {"frontend": ["NUXT_SESSION_PASSWORD"], "backend": ["DJANGO_SECRET_KEY"]}}, "backend"),
        ("backend_db_manifest_data", {"ports": {"backend": 8000}}, "database"),
    ],
)
def test_get_template_packs_raises_on_required_envs_for_not_owned_part(request, pack_factory, manifest_fixture, manifest_overrides, wrong_part):
    """
    Sprawdza, czy pack z required_envs dla części, której nie jest właścicielem, przerywa tworzenie rejestru błędem InvalidTemplatePackError (arch 13.4).
    Parametryzacja: pack frontendu z required_envs dla backend, pack backend-db bez portu database z required_envs dla database.
    """
    manifest_data = {**request.getfixturevalue(manifest_fixture), **manifest_overrides}
    pack_factory("pack_a", manifest_data)

    resolver = Resolver()
    with pytest.raises(InvalidTemplatePackError) as pr:
        resolver.get_template_packs()
    assert pr.value.pack_name == "pack_a"
    assert wrong_part in pr.value.reason

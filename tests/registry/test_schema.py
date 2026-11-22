import pytest
from pydantic import ValidationError

from generator.registry.schema import Manifest


@pytest.mark.parametrize("manifest_fixture", ["backend_db_manifest_data", "frontend_manifest_data"])
def test_manifest_accepts_manifest_with_and_without_database(request, manifest_fixture):
    """
    Sprawdza, czy Manifest ze wszystkimi danymi z arch 13.4 jest poprawny, a sekcja database jest opcjonalna.
    Parametryzacja: manifest z sekcją database, manifest bez sekcji database.
    """
    manifest_data = request.getfixturevalue(manifest_fixture)

    manifest = Manifest.model_validate(manifest_data)

    assert manifest.model_dump()["database"] == manifest_data.get("database")


def test_manifest_rejects_unknown_type(backend_db_manifest_data):
    """Sprawdza, czy Manifest z typem spoza frontend i backend-db jest odrzucany, np. backend albo database (arch 13.4)."""
    manifest_data = backend_db_manifest_data
    manifest_data["type"] = "backend"

    with pytest.raises(ValidationError) as pr:
        Manifest.model_validate(manifest_data)
    assert [error["loc"] for error in pr.value.errors()] == [("type",)]


def test_manifest_rejects_unknown_stability(backend_db_manifest_data):
    """Sprawdza, czy Manifest z poziomem stabilności spoza alpha, beta i stable jest odrzucany (arch 13.4)."""
    manifest_data = {**backend_db_manifest_data, "stability": "experimental"}

    with pytest.raises(ValidationError) as pr:
        Manifest.model_validate(manifest_data)
    assert [error["loc"] for error in pr.value.errors()] == [("stability",)]


@pytest.mark.parametrize(
    "manifest_overrides",
    [
        {"ports": {"backend": 8000, "database": 5432, "api": 8001}},
        {"required_envs": {"backend": ["DJANGO_SECRET_KEY"], "database": ["POSTGRES_PASSWORD"], "api": ["API_KEY"]}},
    ],
)
def test_manifest_rejects_unknown_part(backend_db_manifest_data, manifest_overrides):
    """
    Sprawdza, czy Manifest z kluczem części spoza frontend, backend i database jest odrzucany (arch 2.3, 13.4).
    Parametryzacja: nieznana część w ports, nieznana część w required_envs.
    """
    manifest_data = {**backend_db_manifest_data, **manifest_overrides}

    with pytest.raises(ValidationError) as pr:
        Manifest.model_validate(manifest_data)
    assert {error["loc"][0] for error in pr.value.errors()} == set(manifest_overrides)


@pytest.mark.parametrize("port", [65536, "8000"])
def test_manifest_rejects_invalid_port(backend_db_manifest_data, port):
    """
    Sprawdza, czy Manifest z domyślnym portem, który nie jest liczbą całkowitą od 1 do 65535, jest odrzucany (spec 5, arch 13.4).
    Pełne granice portu sprawdzają testy schematu konfiguracji, a tutaj zostaje po jednym przypadku na zakres i na typ, żeby potwierdzić, że ports korzysta ze wspólnego typu portu.
    Parametryzacja: 65536, "8000".
    """
    manifest_data = {**backend_db_manifest_data, "ports": {"backend": port, "database": 5432}}

    with pytest.raises(ValidationError) as pr:
        Manifest.model_validate(manifest_data)
    assert [error["loc"] for error in pr.value.errors()] == [("ports", "backend")]


@pytest.mark.parametrize("env_name", ["AB", "1AB"])
def test_manifest_rejects_invalid_required_env_name(backend_db_manifest_data, env_name):
    """
    Sprawdza, czy Manifest z nazwą sekretu w required_envs niezgodną z regułami nazw zmiennych środowiskowych jest odrzucany (spec 5, arch 13.4).
    Parametryzacja: nazwa z 2 znaków, nazwa zaczynająca się cyfrą.
    """
    manifest_data = {**backend_db_manifest_data, "required_envs": {"backend": [env_name]}}

    with pytest.raises(ValidationError) as pr:
        Manifest.model_validate(manifest_data)
    assert [error["loc"] for error in pr.value.errors()] == [("required_envs", "backend", 0)]


@pytest.mark.parametrize(
    "missing_field",
    [
        "name",
        "type",
        "version",
        "framework",
        "framework.name",
        "framework.version",
        "language",
        "language.name",
        "language.version",
        "database.engine",
        "database.version",
        "stability",
        "ports",
        "contributions",
        "required_envs",
    ],
)
def test_manifest_rejects_missing_required_field(backend_db_manifest_data, missing_field):
    """
    Sprawdza, czy Manifest bez którejś z wymaganych danych z arch 13.4 jest odrzucany.
    Parametryzacja: każde pole poza database oraz name i version w framework i language, a engine i version w database.
    """
    *parent_keys, missing_key = missing_field.split(".")
    section = backend_db_manifest_data
    for parent_key in parent_keys:
        section = section[parent_key]
    del section[missing_key]

    with pytest.raises(ValidationError) as pr:
        Manifest.model_validate(backend_db_manifest_data)
    assert [(error["loc"], error["type"]) for error in pr.value.errors()] == [(tuple(missing_field.split(".")), "missing")]

import pytest
from pydantic import ValidationError

from generator.common.schema import ProjectPart
from generator.configuration.schema import ConfigFile
from tests.configuration.helpers import remove_field, set_field


def test_config_file_accepts_config_without_ports_and_envs(config_data):
    """Sprawdza, czy ConfigFile z samymi wymaganymi danymi jest poprawny, bo porty i zmienne środowiskowe można pominąć (arch 10.6, 10.7, 10.8)."""
    config_file = ConfigFile.model_validate(config_data)

    assert config_file.ports == {}
    assert config_file.envs == {}


def test_config_file_accepts_ports_and_envs_for_each_part(config_data, ports_data, envs_data):
    """Sprawdza, czy ConfigFile z portami i zmiennymi środowiskowymi podanymi osobno dla frontend, backend i database jest poprawny (arch 2.3, 10.6, 10.7)."""
    config_file = ConfigFile.model_validate({**config_data, "ports": ports_data, "envs": envs_data})

    assert config_file.ports == ports_data
    assert config_file.envs is not None
    assert {part: {name: value.get_secret_value() for name, value in part_envs.items()} for part, part_envs in config_file.envs.items()} == envs_data


@pytest.mark.parametrize("missing_field", ["version", "project", "project.name", "project.output_dir", "frontend", "backend"])
def test_config_file_rejects_missing_required_field(config_data, missing_field):
    """
    Sprawdza, czy ConfigFile bez którejś z wymaganych danych jest odrzucany (KA-NEG-04, spec 5, arch 10.8).
    Parametryzacja: version, project, project.name, project.output_dir, frontend, backend.
    """
    config = config_data
    remove_field(config, missing_field)
    with pytest.raises(ValidationError) as pr:
        ConfigFile.model_validate(config)

    assert [(error["loc"], error["type"]) for error in pr.value.errors()] == [(tuple(missing_field.split(".")), "missing")]


@pytest.mark.parametrize("project_name", ["a", "a" * 127, "my_app-2x", "app1"])
def test_project_name_accepts_valid_names(config_data, project_name):
    """
    Sprawdza, czy nazwa projektu zgodna z regułami jest przyjmowana, także na granicach reguł (spec 5).
    Parametryzacja: jedna litera, 127 znaków, cyfry oraz _ i - w środku, nazwa kończąca się cyfrą.
    """
    config = config_data
    set_field(config, "project.name", project_name)
    config_file = ConfigFile.model_validate(config)

    assert config_file.project.name == project_name


@pytest.mark.parametrize("project_name", ["a" * 128, "", "1app", "_app", "-app", "app_", "app-", "MyApp", "my app", "my.app", "my/app", "zażółć", "app\n"])
def test_project_name_rejects_invalid_names(config_data, project_name):
    """
    Sprawdza, czy nazwa projektu niezgodna z regułami jest odrzucana (spec 5).
    Parametryzacja: 128 znaków, pusty tekst, początek od cyfry, _ albo -, koniec na _ albo -, wielkie litery, spacja, kropka, /, polskie znaki, znak nowej linii na końcu.
    """
    set_field(config_data, "project.name", project_name)

    with pytest.raises(ValidationError) as pr:
        ConfigFile.model_validate(config_data)

    assert [error["loc"] for error in pr.value.errors()] == [("project", "name")]


def test_output_dir_accepts_absolute_path(config_data, tmp_path):
    """Sprawdza, czy katalog docelowy podany jako ścieżka bezwzględna jest przyjmowany (spec 5)."""
    set_field(config_data, "project.output_dir", tmp_path)

    config_file = ConfigFile.model_validate(config_data)

    assert config_file.project.output_dir == tmp_path


@pytest.mark.parametrize("output_dir", ["projects", "./projects", "~/projects", "", "C:projects", "\\projects"])
def test_output_dir_rejects_relative_path(config_data, output_dir):
    """
    Sprawdza, czy katalog docelowy, który nie jest ścieżką bezwzględną, jest odrzucany (spec 5).
    Parametryzacja: projects, ./projects, ~/projects, pusty tekst, C:projects, ścieżka zaczynająca się backslashem bez litery dysku.
    """
    set_field(config_data, "project.output_dir", output_dir)

    with pytest.raises(ValidationError) as pr:
        ConfigFile.model_validate(config_data)

    assert [error["loc"] for error in pr.value.errors()] == [("project", "output_dir")]


@pytest.mark.parametrize("port", [1, 65535, None])
def test_ports_accept_valid_port_or_null(config_data, port):
    """
    Sprawdza, czy port części jest przyjmowany, gdy jest liczbą całkowitą od 1 do 65535 albo null oznaczającym port domyślny (spec 5, arch 10.6).
    Parametryzacja: 1, 65535, null.
    """
    config_data["ports"] = {"backend": port}

    config_file = ConfigFile.model_validate(config_data)

    assert config_file.ports == {"backend": port}


@pytest.mark.parametrize("port", [0, 65536, -1, "8000", 8000.5, True])
def test_ports_reject_invalid_port(config_data, port):
    """
    Sprawdza, czy port części, który nie jest liczbą całkowitą od 1 do 65535, jest odrzucany (spec 5).
    Parametryzacja: 0, 65536, -1, "8000", 8000.5, true.
    """
    config_data["ports"] = {"backend": port}

    with pytest.raises(ValidationError) as pr:
        ConfigFile.model_validate(config_data)

    assert [error["loc"] for error in pr.value.errors()] == [("ports", "backend")]


@pytest.mark.parametrize(("field", "value"), [("ports", 8001), ("envs", {"API_KEY": "a" * 32})])
def test_config_file_rejects_unknown_part(config_data, field, value):
    """
    Sprawdza, czy klucz części spoza frontend, backend i database jest odrzucany (arch 2.3).
    Parametryzacja: nieznana część w ports, nieznana część w envs.
    """
    config_data[field] = {"not_backend": value}

    with pytest.raises(ValidationError) as pr:
        ConfigFile.model_validate(config_data)

    assert [error["loc"] for error in pr.value.errors()] == [(field, "not_backend", "[key]")]


@pytest.mark.parametrize("env_name", ["ABC", "_AB", "A_1", "AUTH__SECRET_KEY"])
def test_env_name_accepts_valid_names(config_data, env_name):
    """
    Sprawdza, czy nazwa zmiennej środowiskowej zgodna z regułami jest przyjmowana, także najkrótsza dozwolona (spec 5).
    Parametryzacja: ABC, _AB, A_1, AUTH__SECRET_KEY.
    """
    config_data["envs"] = {"backend": {env_name: "a" * 32}}

    config_file = ConfigFile.model_validate(config_data)

    assert config_file.envs is not None
    assert list(config_file.envs[ProjectPart.BACKEND]) == [env_name]


@pytest.mark.parametrize("env_name", ["AB", "1AB", "secret_key", "SECRET-KEY", "SECRET KEY", "SECRET_KEY\n"])
def test_env_name_rejects_invalid_names(config_data, env_name):
    """
    Sprawdza, czy nazwa zmiennej środowiskowej niezgodna z regułami jest odrzucana (KA-NEG-06, spec 5).
    Parametryzacja: AB, 1AB, małe litery, znak -, spacja, znak nowej linii na końcu.
    """
    config_data["envs"] = {"backend": {env_name: "a" * 32}}

    with pytest.raises(ValidationError) as pr:
        ConfigFile.model_validate(config_data)

    assert [error["loc"] for error in pr.value.errors()] == [("envs", "backend", env_name, "[key]")]


@pytest.mark.parametrize("env_value", ["a1" * 16, "a" * 14 + "._-" + "b" * 15])
def test_env_value_accepts_valid_values(config_data, env_value):
    """
    Sprawdza, czy wartość zmiennej środowiskowej zgodna z regułami jest przyjmowana, także najkrótsza dozwolona (spec 5).
    Parametryzacja: 32 litery i cyfry, 32 znaki z . _ - w środku.
    """
    config_data["envs"] = {"backend": {"AUTH__SECRET_KEY": env_value}}

    config_file = ConfigFile.model_validate(config_data)

    assert config_file.envs is not None
    assert config_file.envs[ProjectPart.BACKEND]["AUTH__SECRET_KEY"].get_secret_value() == env_value


@pytest.mark.parametrize(
    "env_value",
    [
        "a" * 31,
        "a" * 16 + " " + "a" * 15,
        "a" * 16 + "=" + "a" * 15,
        "a" * 16 + "$" + "a" * 15,
        "a" * 16 + "#" + "a" * 15,
        "a" * 16 + '"' + "a" * 15,
        "a" * 16 + "\n" + "a" * 15,
        12345678901234567890123456789012,
    ],
)
def test_env_value_rejects_invalid_values(config_data, env_value):
    """
    Sprawdza, czy wartość zmiennej środowiskowej niezgodna z regułami jest odrzucana (KA-NEG-06, spec 5).
    Parametryzacja: 31 znaków, spacja, =, $, #, cudzysłów, znak nowej linii, liczba podana w YAML bez cudzysłowów.
    """
    config_data["envs"] = {"backend": {"AUTH__SECRET_KEY": env_value}}

    with pytest.raises(ValidationError) as pr:
        ConfigFile.model_validate(config_data)

    assert [error["loc"] for error in pr.value.errors()] == [("envs", "backend", "AUTH__SECRET_KEY")]

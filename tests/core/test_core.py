import pytest

from generator.common.errors import GeneratorError
from generator.configuration.schema import ConfigFile
from tests.configuration.helpers import write_config_file


def test_get_config_returns_config_for_frontend_and_backend_from_registry(core, config_data, core_config_path):
    """
    Sprawdza, czy konfiguracja z packiem frontendu i packiem backend-db z rejestru przechodzi sprawdzenie packów i jest zwracana bez zmian (arch 6.4, 13.7.3).
    To pozytywny odpowiednik KA-NEG-01 i KA-NEG-02, czyli sprawdzenie, że Core nie odrzuca poprawnej pary.
    """
    write_config_file(core_config_path, config_data)

    config_file = core._get_config()

    assert config_file == ConfigFile.model_validate(config_data)


@pytest.mark.parametrize("frontend", ["unknown_pack", "test_backend"])
def test_get_config_raises_on_unknown_frontend(core, config_data, core_config_path, frontend):
    """
    Sprawdza, czy frontend spoza rejestru albo pack, który nie jest packiem frontendu, kończy się błędem GeneratorError z nazwą packa w komunikacie (KA-NEG-01, spec 8).
    Parametryzacja: nazwa spoza rejestru, nazwa packa backend-db.
    """
    write_config_file(core_config_path, {**config_data, "frontend": frontend})

    with pytest.raises(GeneratorError) as pr:
        core._get_config()

    assert frontend in str(pr.value)


@pytest.mark.parametrize("backend", ["unknown_pack", "test_frontend"])
def test_get_config_raises_on_unknown_backend(core, config_data, core_config_path, backend):
    """
    Sprawdza, czy backend spoza rejestru albo pack, który nie jest packiem backend-db, kończy się błędem GeneratorError z nazwą packa w komunikacie (KA-NEG-02, spec 8).
    Parametryzacja: nazwa spoza rejestru, nazwa packa frontendu.
    """
    write_config_file(core_config_path, {**config_data, "backend": backend})

    with pytest.raises(GeneratorError) as pr:
        core._get_config()

    assert backend in str(pr.value)

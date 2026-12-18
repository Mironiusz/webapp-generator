import socket

import pytest

from generator.configuration.loader import Loader
from generator.configuration.normalization import Normalizer
from generator.configuration.schema import ConfigFile
from generator.registry.schema import Manifest
from tests.cli.helpers import DOWN, ENTER, type_answer, type_into_wizard
from tests.configuration.helpers import get_secret_values

SECRET = "user-secret-0123456789-abcdefghij"


def test_get_answers_returns_config_with_user_answers(run_wizard, wizard_keys, default_answers_data, free_ports):
    """Sprawdza, czy podane dane, packi, port i sekret trafiają do konfiguracji, a części bez własnej odpowiedzi dostają port domyślny i brak sekretu (KA-GEN-02, spec 4.1, arch 10.8)."""
    wizard_keys["backend_port"] = type_answer(str(free_ports["other"]))
    wizard_keys["backend_secret"] = SECRET + ENTER
    default_answers_data["ports"]["backend"] = free_ports["other"]
    default_answers_data["envs"] = {"backend": {"DJANGO_SECRET_KEY": SECRET}}

    answers = run_wizard(wizard_keys)

    assert answers.config_file == ConfigFile.model_validate(default_answers_data)
    assert answers.force is False


def test_get_answers_asks_only_about_parts_of_selected_packs(run_wizard, wizard_keys, free_ports):
    """Sprawdza, czy po wyborze packa backend-db bez osobnej bazy danych kreator nie pyta o port ani sekret bazy (arch 10.6, 10.7)."""
    wizard_keys["backend"] = DOWN + ENTER
    del wizard_keys["database_port"]
    del wizard_keys["database_secret"]

    answers = run_wizard(wizard_keys)

    assert answers.config_file.backend == "test_backend"
    assert answers.config_file.ports == {"frontend": free_ports["frontend"], "backend": free_ports["backend"]}


@pytest.mark.parametrize(
    ("question", "wrong"),
    [
        pytest.param("name", "My Project", id="project_name"),
        pytest.param("output_dir", "output", id="relative_output_dir"),
        pytest.param("backend_port", "0", id="port_out_of_range"),
        pytest.param("backend_secret", "short", id="short_secret"),
    ],
)
def test_get_answers_does_not_accept_answer_in_wrong_format(run_wizard, wizard_keys, default_answers_data, output_dir, free_ports, question, wrong):
    """
    Sprawdza, czy odpowiedzi w złym formacie nie da się zatwierdzić, a po poprawieniu kreator idzie dalej (arch 10.2, spec 5).
    Parametryzacja: nazwa projektu ze spacją i wielkimi literami, względna ścieżka istniejącego katalogu docelowego, port spoza zakresu, za krótki sekret.
    Pusty sekret po poprawieniu oznacza losowanie. Wszystkie granice formatów sprawdzają testy schematu konfiguracji.
    """
    correct_by_question = {"name": "my-project", "output_dir": str(output_dir), "backend_port": str(free_ports["backend"]), "backend_secret": ""}
    wizard_keys[question] = type_answer(wrong) + type_answer(correct_by_question[question])

    answers = run_wizard(wizard_keys)

    assert answers.config_file == ConfigFile.model_validate(default_answers_data)


@pytest.mark.parametrize("target_kind", ["missing", "file"])
def test_get_answers_asks_again_about_invalid_output_dir(run_wizard, wizard_keys, shown_messages, output_dir, tmp_path, target_kind):
    """
    Sprawdza, czy katalog docelowy, w którym nie powstanie projekt, kończy się komunikatem z tą ścieżką i ponownym pytaniem, a nie błędem generatora (arch 10.2, 10.3).
    Parametryzacja: nieistniejąca ścieżka, ścieżka do pliku.
    """
    invalid_dir = tmp_path / "invalid"
    if target_kind == "file":
        invalid_dir.write_text("", encoding="utf-8")
    wizard_keys["output_dir"] = type_answer(str(invalid_dir)) + type_answer(str(output_dir))

    answers = run_wizard(wizard_keys)

    assert answers.config_file.project.output_dir == output_dir
    assert str(invalid_dir) in shown_messages[0]


def test_get_answers_asks_again_about_conflicting_port(run_wizard, wizard_keys, shown_messages, free_ports):
    """Sprawdza, czy port wybrany już dla innej części kończy się komunikatem z tym portem i ponownym pytaniem (KA-NEG-03, arch 10.6)."""
    wizard_keys["backend_port"] = type_answer(str(free_ports["frontend"])) + type_answer(str(free_ports["other"]))

    answers = run_wizard(wizard_keys)

    assert answers.config_file.ports["backend"] == free_ports["other"]
    assert str(free_ports["frontend"]) in shown_messages[0]


def test_get_answers_asks_again_about_occupied_port(run_wizard, wizard_keys, shown_messages, free_ports):
    """Sprawdza, czy port domyślny używany przez inny proces kończy się komunikatem z tym portem i ponownym pytaniem, bo portu zajętego nie można użyć (KA-NEG-03, arch 10.6)."""
    wizard_keys["backend_port"] = ENTER + type_answer(str(free_ports["other"]))

    with socket.socket() as other_process_socket:
        other_process_socket.bind(("127.0.0.1", free_ports["backend"]))
        other_process_socket.listen()
        answers = run_wizard(wizard_keys)

    assert answers.config_file.ports["backend"] == free_ports["other"]
    assert str(free_ports["backend"]) in shown_messages[0]


def test_get_answers_returns_force_after_consent_to_replace_project_dir(run_wizard, wizard_keys, previous_project_file):
    """Sprawdza, czy potwierdzenie przy niepustym katalogu projektu daje zgodę, a jego zawartość zostaje, bo usuwa ją dopiero finalizacja (arch 10.2, 10.3)."""
    wizard_keys["consent"] = "y"

    answers = run_wizard(wizard_keys)

    assert answers.force is True
    assert previous_project_file.read_text(encoding="utf-8") == "previous project"


@pytest.mark.usefixtures("previous_project_file")
@pytest.mark.parametrize("refusal", ["n", ENTER], ids=["no", "enter"])
def test_get_answers_asks_about_project_again_after_refused_consent(run_wizard, wizard_keys, refusal):
    """
    Sprawdza, czy bez zgody na niepusty katalog projektu kreator pyta o projekt jeszcze raz z poprzednimi odpowiedziami i nie zwraca zgody (arch 10.2, 10.3).
    Parametryzacja: odmowa, sam enter, który nie może oznaczać zgody na usunięcie plików.
    """
    wizard_keys["consent"] = refusal + "-2" + ENTER + ENTER

    answers = run_wizard(wizard_keys)

    assert answers.config_file.project.name == "my-project-2"
    assert answers.force is False


@pytest.mark.usefixtures("previous_project_file")
def test_get_answers_does_not_ask_for_consent_with_force(run_wizard, wizard_keys):
    """Sprawdza, czy zgoda podana flagą --force wystarcza i kreator nie pyta o nią drugi raz (spec 5, arch 10.3)."""
    answers = run_wizard(wizard_keys, force=True)

    assert answers.force is True


def test_get_answers_asks_about_project_again_when_project_path_is_file(run_wizard, wizard_keys, shown_messages, output_dir):
    """Sprawdza, czy plik o nazwie projektu w katalogu docelowym kończy się komunikatem z tą ścieżką i ponownym pytaniem, bo zgoda dotyczy tylko katalogu projektu (arch 10.3)."""
    project_path = output_dir / "my-project"
    project_path.write_text("", encoding="utf-8")
    wizard_keys["consent"] = "-2" + ENTER + ENTER

    answers = run_wizard(wizard_keys)

    assert answers.config_file.project.name == "my-project-2"
    assert str(project_path) in shown_messages[0]


def test_get_answers_asks_once_about_secret_required_in_many_parts(run_wizard, wizard_keys, frontend_manifest_data, backend_db_manifest_data):
    """Sprawdza, czy o sekret wymagany przez backend i bazę danych kreator pyta raz, a po normalizacji podana wartość jest w obu częściach (arch 10.7)."""
    backend_db_manifest_data["required_envs"] = {"backend": ["POSTGRES_PASSWORD"], "database": ["POSTGRES_PASSWORD"]}
    wizard_keys["backend_secret"] = SECRET + ENTER
    del wizard_keys["database_secret"]

    config_file = run_wizard(wizard_keys).config_file

    frontend_manifest, backend_manifest = (Manifest.model_validate(data) for data in (frontend_manifest_data, backend_db_manifest_data))
    envs = get_secret_values(Normalizer(config_file, frontend_manifest, backend_manifest).run_normalization().envs)
    assert envs["backend"] == envs["database"] == {"POSTGRES_PASSWORD": SECRET}


def test_get_answers_saves_config_file_that_repeats_generation(run_wizard, wizard_keys, shown_messages, saved_config_path):
    """Sprawdza, czy zapisany plik konfiguracyjny po wczytaniu daje tę samą konfigurację, razem z podanym sekretem, a kreator pokazuje jego ścieżkę (KA-GEN-02, arch 6.3)."""
    wizard_keys["backend_secret"] = SECRET + ENTER

    config_file = run_wizard(wizard_keys).config_file

    saved_config_file = Loader(saved_config_path).get_config()
    assert saved_config_file == config_file
    assert saved_config_file.envs is not None
    assert get_secret_values(saved_config_file.envs) == {"backend": {"DJANGO_SECRET_KEY": SECRET}}
    assert str(saved_config_path) in shown_messages[0]


@pytest.mark.parametrize(("answer", "is_overwritten"), [("y", True), ("n", False), (ENTER, False)], ids=["yes", "no", "enter"])
def test_get_answers_overwrites_config_file_only_after_confirmation(run_wizard, wizard_keys, default_answers_data, saved_config_path, answer, is_overwritten):
    """
    Sprawdza, czy istniejący plik konfiguracyjny jest nadpisywany tylko po potwierdzeniu, a odmowa nie traci odpowiedzi (arch 6.3).
    Parametryzacja: zgoda, odmowa, sam enter.
    """
    saved_config_path.write_text("previous config", encoding="utf-8")
    wizard_keys["overwrite"] = answer

    answers = run_wizard(wizard_keys)

    assert (saved_config_path.read_text(encoding="utf-8") != "previous config") is is_overwritten
    assert answers.config_file == ConfigFile.model_validate(default_answers_data)


def test_get_answers_returns_answers_when_config_file_cannot_be_saved(run_wizard, wizard_keys, default_answers_data, shown_messages, saved_config_path):
    """Sprawdza, czy nieudany zapis pliku konfiguracyjnego, np. gdy pod jego ścieżką jest katalog, kończy się komunikatem z tą ścieżką, a nie utratą odpowiedzi."""
    saved_config_path.mkdir()
    wizard_keys["overwrite"] = "y"

    answers = run_wizard(wizard_keys)

    assert answers.config_file == ConfigFile.model_validate(default_answers_data)
    assert saved_config_path.name in shown_messages[0]


@pytest.mark.parametrize("question", ["name", "frontend", "database_secret"])
def test_get_answers_is_interrupted_by_ctrl_c(create_wizard, wizard_keys, saved_config_path, question):
    """
    Sprawdza, czy ctrl+c przerywa kreator wyjątkiem KeyboardInterrupt, który main.py zamienia na kod wyjścia 130, i nie zostawia pliku konfiguracyjnego (arch 6.10).
    Parametryzacja: pierwsze pytanie tekstowe, wybór z listy, ostatnie pytanie przed zapisem.
    """
    questions = list(wizard_keys)
    answered_keys = "".join(wizard_keys[name] for name in questions[: questions.index(question)])

    with pytest.raises(KeyboardInterrupt):
        type_into_wizard(create_wizard(), answered_keys)

    assert not saved_config_path.exists()

from collections.abc import Callable, Collection
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import questionary
import yaml
from pydantic import TypeAdapter, ValidationError

from generator.common.errors import InvalidConfigurationError
from generator.common.schema import ENV_VALUE_MIN_LENGTH, PROJECT_MAX_PORT, PROJECT_MIN_PORT, EnvValue, Port
from generator.configuration.schema import PROJECT_NAME_MAX_LENGTH, ConfigFile, OutputDir, ProjectConfig, ProjectName
from generator.configuration.validation import check_target_dir, is_port_free, is_project_dir_empty
from generator.registry.schema import Manifest, TemplatePack, TemplatePackType

ERROR_STYLE = "fg:ansired"

NAME_RULE = f"Use lowercase letters, digits, _ and -. Start with a letter, end with a letter or a digit, at most {PROJECT_NAME_MAX_LENGTH} characters"
OUTPUT_DIR_RULE = "Enter an absolute path"
PORT_RULE = f"Enter a whole number from {PROJECT_MIN_PORT} to {PROJECT_MAX_PORT}"
SECRET_RULE = f"Use letters, digits, ., _ and -, at least {ENV_VALUE_MIN_LENGTH} characters, or leave it empty"


@dataclass(frozen=True)
class WizardAnswers:
    """Odpowiedzi z kreatora. force to zgoda na zastąpienie niepustego katalogu projektu, której nie ma w konfiguracji."""

    config_file: ConfigFile
    force: bool


def _matches(expected_type: Any, rule: str) -> Callable[[str], bool | str]:
    """Zwraca walidator questionary, który sprawdza odpowiedź podanym typem i przy błędzie pokazuje regułę."""
    adapter = TypeAdapter(expected_type)

    def validate(answer: str) -> bool | str:
        """Zwraca True albo regułę, której odpowiedź nie spełnia."""
        try:
            adapter.validate_strings(answer)
        except ValidationError:
            return rule
        return True

    return validate


class Wizard:
    """
    Tryb kreatora, w którym użytkownik podaje dane projektu w konsoli (6.3).
    Format odpowiedzi jest sprawdzany w trakcie pisania, a katalogi i porty dopiero po odpowiedzi, bo questionary sprawdza odpowiedź po każdym znaku.
    Pytania idą przez unsafe_ask, bo zwykłe ask po ctrl+c zwraca None zamiast przerwać generator.
    """

    def __init__(self, available_packs: dict[str, TemplatePack], force: bool) -> None:
        self.available_packs = available_packs
        self.force = force

    def _show_error(self, message: str) -> None:
        """Pokazuje powód, dla którego kreator powtarza pytanie."""
        questionary.print(message, style=ERROR_STYLE)

    def _ask_output_dir(self, default: str) -> str:
        """Pyta o katalog docelowy, aż użytkownik poda istniejący katalog z prawem zapisu."""
        while True:
            output_dir: str = questionary.path("Directory for your project", default=default, only_directories=True, validate=_matches(OutputDir, OUTPUT_DIR_RULE)).unsafe_ask()
            try:
                check_target_dir(Path(output_dir))
            except InvalidConfigurationError as e:
                self._show_error(e.reason)
                default = output_dir
            else:
                return output_dir

    def _ask_project(self) -> tuple[ProjectConfig, bool]:
        """
        Pyta o nazwę projektu i katalog docelowy, aż katalog projektu da się utworzyć albo użytkownik zgodzi się go zastąpić.
        Zwraca sekcję project i zgodę na zastąpienie niepustego katalogu projektu (10.3).
        """
        name = ""
        output_dir = ""
        while True:
            name = questionary.text("Project name", default=name, validate=_matches(ProjectName, NAME_RULE)).unsafe_ask()
            output_dir = self._ask_output_dir(default=output_dir)
            project = ProjectConfig(name=name, output_dir=Path(output_dir))
            project_dir = project.output_dir / project.name

            try:
                is_empty = is_project_dir_empty(project_dir)
            except InvalidConfigurationError as e:
                self._show_error(e.reason)
                continue

            if is_empty or self.force:
                return project, self.force

            if questionary.confirm(f"{project_dir} is not empty. Delete its content and replace it with the new project?", default=False).unsafe_ask():
                return project, True

    def _ask_pack(self, message: str, pack_type: TemplatePackType) -> str:
        """Pyta o template pack podanego typu i zwraca nazwę jego katalogu."""
        choices = [questionary.Choice(f"{pack.manifest.name} ({pack.manifest.stability})", value=name) for name, pack in self.available_packs.items() if pack.manifest.type is pack_type]
        pack_name: str = questionary.select(message, choices).unsafe_ask()
        return pack_name

    def _ask_port(self, part: str, default_port: Port, taken_ports: Collection[Port]) -> Port:
        """Pyta o port części projektu, aż użytkownik poda port, którego nie używa ani inna część projektu, ani inny proces (10.6)."""
        default = str(default_port)
        while True:
            default = questionary.text(f"Port for {part}", default=default, validate=_matches(Port, PORT_RULE)).unsafe_ask()
            port = int(default)
            if port in taken_ports:
                self._show_error(f"Port {port} is already used by another part of your project")
            elif not is_port_free(port):
                self._show_error(f"Port {port} is already used by another process")
            else:
                return port

    def _ask_ports(self, manifests: list[Manifest]) -> dict[str, Port]:
        """Pyta o port każdej części projektu, podpowiadając port domyślny z manifestu."""
        ports: dict[str, Port] = {}
        for manifest in manifests:
            for part, default_port in manifest.ports.items():
                ports[part.value] = self._ask_port(part.value, default_port, ports.values())

        return ports

    def _ask_envs(self, manifests: list[Manifest]) -> dict[str, dict[str, str]]:
        """
        Pyta o sekrety wymagane przez template packi. Pusta odpowiedź oznacza, że sekret wylosuje normalizacja.
        O sekret wymagany w kilku częściach pyta raz, bo normalizacja sama przenosi jego wartość do pozostałych części (10.7).
        """
        matches_secret = _matches(EnvValue, SECRET_RULE)
        asked_names: set[str] = set()
        envs: dict[str, dict[str, str]] = {}
        for manifest in manifests:
            for part, names in manifest.required_envs.items():
                for name in names:
                    if name in asked_names:
                        continue
                    asked_names.add(name)

                    secret = questionary.password(f"{name} for {part.value} (leave empty to generate it)", validate=lambda answer: not answer or matches_secret(answer)).unsafe_ask()
                    if secret:
                        envs.setdefault(part.value, {})[name] = secret

        return envs

    def _save_answers(self, project_name: str, answers: dict[str, Any]) -> None:
        """
        Zapisuje odpowiedzi jako plik konfiguracyjny w bieżącym katalogu, żeby dało się ponowić generację bez kreatora (6.3).
        Podane sekrety są w pliku jawnie, bo bez nich ponowiona generacja dałaby inny projekt.
        Nieudany zapis nie przerywa generacji, bo odpowiedzi użytkownika są już kompletne.
        """
        path = Path.cwd() / f"{project_name}.yaml"
        if path.exists() and not questionary.confirm(f"{path} already exists. Overwrite it?", default=False).unsafe_ask():
            questionary.print("Your answers were not saved")
            return

        try:
            path.write_text(yaml.safe_dump(answers, sort_keys=False, allow_unicode=True), encoding="utf-8")
        except OSError as e:
            self._show_error(f"Your answers were not saved: {e}")
        else:
            questionary.print(f"Your answers were saved to {path}")

    def get_answers(self) -> WizardAnswers:
        """Pyta użytkownika o dane projektu, zapisuje je jako plik konfiguracyjny i zwraca razem ze zgodą na zastąpienie katalogu projektu."""
        project, force = self._ask_project()
        frontend = self._ask_pack("Frontend", TemplatePackType.FRONTEND)
        backend = self._ask_pack("Backend and database", TemplatePackType.BACKEND_DB)
        manifests = [self.available_packs[name].manifest for name in (frontend, backend)]

        answers = {
            "version": 1,
            "project": project.model_dump(mode="json"),
            "frontend": frontend,
            "backend": backend,
            "ports": self._ask_ports(manifests),
            "envs": self._ask_envs(manifests),
        }
        config_file = ConfigFile.model_validate(answers)
        self._save_answers(project.name, answers)

        return WizardAnswers(config_file, force)

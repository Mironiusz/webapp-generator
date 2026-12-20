from collections.abc import Mapping
from pathlib import Path
from typing import Any, override

import yaml

from generator.common.errors import GeneratorError, InvalidTemplatePackError, format_yaml_error
from generator.common.files import read_text_file, write_text_file
from generator.planning.schema import SourceFiles
from generator.registry.schema import TemplatePack, TemplatePackType
from generator.settings.config import COMPOSE_FILE_NAME, GITIGNORE_FILE_NAME, GITIGNORE_PATTERNS, README_FILE_NAME, STAGING_DIR
from generator.settings.logger import get_logger
from generator.settings.readme import README_INTRO, README_OUTRO

logger = get_logger(__name__)

TEMPLATE_PACK_ORDER = (TemplatePackType.FRONTEND, TemplatePackType.BACKEND_DB)

COMPOSE_SECTIONS = ("services", "volumes", "networks")


class ComposeDumper(yaml.SafeDumper):
    """Zapisuje docker-compose.yml bez aliasów, bo klucze x- z kotwicami do niego nie trafiają."""

    @override
    def ignore_aliases(self, _data: Any) -> bool:
        """Każe powtarzać wspólne wartości w całości."""
        return True


class Step4:
    """Krok 4: pliki składane z contributions i .gitignore w roocie projektu."""

    def __init__(self, contribution_files: Mapping[TemplatePackType, SourceFiles], template_packs: Mapping[TemplatePackType, TemplatePack]):
        self.contribution_files = contribution_files
        self.template_packs = template_packs

    def _create_gitignore(self) -> None:
        """Zapisuje stały .gitignore w roocie stagingu."""
        file_content = "\n".join(GITIGNORE_PATTERNS)
        write_text_file(file_content, STAGING_DIR / GITIGNORE_FILE_NAME)

    def _create_readme(self) -> None:
        """Składa README.md ze wstępu, contributions i zakończenia."""
        readme_content_list = [README_INTRO.strip()]
        for pack in TEMPLATE_PACK_ORDER:
            contribution_path = self.contribution_files[pack].source_dir / README_FILE_NAME
            if contribution_path.is_file():
                contribution_part_content = read_text_file(contribution_path).strip()
                if contribution_part_content:
                    readme_content_list.append(contribution_part_content)

        readme_content_list.append(README_OUTRO.strip())

        readme_content = "\n\n".join(readme_content_list) + "\n"

        write_text_file(readme_content, STAGING_DIR / README_FILE_NAME)

    def _load_compose_contribution(self, contributions_dir: Path) -> dict[str, Any]:
        """Wczytuje contribution template packa do docker-compose.yml."""
        compose_path = contributions_dir / COMPOSE_FILE_NAME

        compose_content = read_text_file(compose_path)

        try:
            compose_object = yaml.safe_load(compose_content)
        except yaml.YAMLError as e:
            raise GeneratorError(f"Compose contribution {compose_path} is not valid YAML: {format_yaml_error(e)}") from e

        if compose_object is None:
            raise GeneratorError(f"Compose contribution {compose_path} is empty")

        if not isinstance(compose_object, dict):
            raise GeneratorError(f"Compose contribution {compose_path} invalid: root is not a mapping")

        return compose_object

    def _validate_compose_contribution(self, compose: Mapping[str, Any], template_pack: TemplatePack) -> None:
        """Sprawdza, czy contribution ma tylko dozwolone sekcje i usługę dla każdej części packa."""
        unknown_keys = [key for key in compose if key not in COMPOSE_SECTIONS and not key.startswith("x-")]
        if unknown_keys:
            raise InvalidTemplatePackError(template_pack.name, f"Unknown root keys in {COMPOSE_FILE_NAME} contribution: {', '.join(unknown_keys)}")

        services = compose.get("services") or {}
        missing_parts = [part for part in template_pack.manifest.ports if part not in services]
        if missing_parts:
            raise InvalidTemplatePackError(template_pack.name, f"No services for project parts in {COMPOSE_FILE_NAME} contribution: {', '.join(missing_parts)}")

    def _merge_compose_section(self, section_name: str, contributions: Mapping[TemplatePackType, Mapping[str, Any]]) -> dict[str, Any]:
        """
        Scala jedną sekcję docker-compose.yml z obu packów.
        Powtórzona nazwa to błąd, bo jeden pack nadpisałby drugi.
        """
        merged_section: dict[str, Any] = {}
        owners: dict[str, str] = {}
        for pack_type in TEMPLATE_PACK_ORDER:
            pack_name = self.template_packs[pack_type].name
            section = contributions[pack_type].get(section_name) or {}
            for name, definition in section.items():
                if name in owners:
                    raise GeneratorError(f"Template packs {owners[name]} and {pack_name} both define {name} in {section_name} section of {COMPOSE_FILE_NAME}")
                merged_section[name] = definition
                owners[name] = pack_name

        return merged_section

    def _create_compose(self) -> None:
        """
        Składa docker-compose.yml z contributions obu packów.
        Klucze x- nie trafiają do pliku.
        """
        contributions: dict[TemplatePackType, dict[str, Any]] = {}
        for pack_type in TEMPLATE_PACK_ORDER:
            compose = self._load_compose_contribution(self.contribution_files[pack_type].source_dir)
            self._validate_compose_contribution(compose, self.template_packs[pack_type])
            contributions[pack_type] = compose

        merged_compose: dict[str, Any] = {}
        for section_name in COMPOSE_SECTIONS:
            merged_section = self._merge_compose_section(section_name, contributions)
            if merged_section:
                merged_compose[section_name] = merged_section

        compose_content = yaml.dump(merged_compose, Dumper=ComposeDumper, sort_keys=False, allow_unicode=True, width=float("inf"))
        write_text_file(compose_content, STAGING_DIR / COMPOSE_FILE_NAME)

    def write_composed_files(self) -> None:
        """Zapisuje w roocie stagingu wszystkie pliki składane i .gitignore."""
        self._create_gitignore()
        self._create_readme()
        self._create_compose()
        logger.info("Created files from contributions, saved .gitignore")

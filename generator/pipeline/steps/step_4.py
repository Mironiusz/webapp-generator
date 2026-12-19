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
    """Zapisuje docker-compose.yml z rozwiniętymi wartościami kotwic zamiast aliasów, bo klucze x- z kotwicami nie trafiają do pliku."""

    @override
    def ignore_aliases(self, _data: Any) -> bool:
        """Każe zapisywać współdzielone wartości w pełnej postaci w każdym miejscu użycia."""
        return True


class Step4:
    """
    Zarządza wykonaniem kroku 4: złożenie plików składanych z contributions i zapis stałego .gitignore w roocie projektu.
    Krok tworzy w roocie stagingu:

    - docker-compose.yml scalony sekcja po sekcji z contributions template packów
    - README.md ze wstępu, contributions template packów i zakończenia
    - .gitignore z wzorcami .env i .env.local

    Contributions są składane w kolejności frontend, backend-db, a template pack bez contribution do danego pliku jest pomijany.
    Contribution do README.md z samymi białymi znakami jest pomijana tak samo jak jej brak.
    docker-compose.yml ma sekcje services, volumes i networks w tej kolejności, bez pustych sekcji i bez kluczy x-.
    Krok kończy się błędem, jeśli contribution do docker-compose.yml jest pusta albo niepoprawna albo nie ma usługi którejś z części swojego template packa.
    Błędem jest też ta sama nazwa w tej samej sekcji docker-compose.yml u dwóch template packów.
    """

    def __init__(self, contribution_files: Mapping[TemplatePackType, SourceFiles], template_packs: Mapping[TemplatePackType, TemplatePack]):
        self.contribution_files = contribution_files
        self.template_packs = template_packs

    def _create_gitignore(self) -> None:
        """Zapisuje w roocie stagingu stały .gitignore z wzorcami .env i .env.local."""
        file_content = "\n".join(GITIGNORE_PATTERNS)
        write_text_file(file_content, STAGING_DIR / GITIGNORE_FILE_NAME)

    def _create_readme(self) -> None:
        """
        Składa README.md ze wstępu, contributions template packów i zakończenia, a potem zapisuje go w roocie stagingu.
        Contribution z samymi białymi znakami pomija tak samo jak brak contribution.
        Z początku i z końca każdego fragmentu, także wstępu i zakończenia, zdejmuje białe znaki, w tym puste linie.
        Fragmenty łączy jedną pustą linią, a plik kończy jednym znakiem nowej linii.
        """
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
        """
        Wczytuje contribution template packa do docker-compose.yml jako mapę.
        Pusta contribution, niepoprawny YAML i root, który nie jest mapą, kończą się błędem GeneratorError ze ścieżką pliku.
        """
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
        """
        Sprawdza, czy contribution template packa do docker-compose.yml spełnia zasady składania.
        W roocie mogą być tylko sekcje services, volumes i networks oraz klucze x-.
        Każda część, której template pack jest właścicielem, musi mieć usługę o swojej nazwie.
        Błąd zgłasza jako InvalidTemplatePackError z nazwą template packa.
        """
        unknown_keys = [key for key in compose if key not in COMPOSE_SECTIONS and not key.startswith("x-")]
        if unknown_keys:
            raise InvalidTemplatePackError(template_pack.name, f"Unknown root keys in {COMPOSE_FILE_NAME} contribution: {', '.join(unknown_keys)}")

        services = compose.get("services") or {}
        missing_parts = [part for part in template_pack.manifest.ports if part not in services]
        if missing_parts:
            raise InvalidTemplatePackError(template_pack.name, f"No services for project parts in {COMPOSE_FILE_NAME} contribution: {', '.join(missing_parts)}")

    def _merge_compose_section(self, section_name: str, contributions: Mapping[TemplatePackType, Mapping[str, Any]]) -> dict[str, Any]:
        """
        Scala jedną sekcję docker-compose.yml z contributions template packów w kolejności składania.
        Ta sama nazwa w sekcji u dwóch template packów kończy się błędem GeneratorError z nazwami obu packów.
        Brak sekcji i sekcja bez wartości oznaczają, że template pack nic do niej nie wnosi.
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
        Wczytuje i sprawdza contributions do docker-compose.yml, scala je sekcja po sekcji i zapisuje wynik w roocie stagingu.
        Sekcje mają stałą kolejność services, volumes, networks, a pusta sekcja nie trafia do pliku.
        Scalane są tylko te trzy sekcje, więc klucze x- nie trafiają do pliku.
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

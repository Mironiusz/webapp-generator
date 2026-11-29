import subprocess
from collections.abc import Mapping
from pathlib import Path

import yaml

from generator.common.errors import GitError, InvalidTemplatePackError
from generator.common.schema import ProjectPart
from generator.configuration.schema import NormalizedConfig
from generator.planning.schema import GenerationPlan, SourceFiles
from generator.registry.resolver import TEMPLATE_PACK_CONTRIBUTIONS_NAME
from generator.registry.schema import TemplatePack, TemplatePackType
from generator.settings.config import COMPOSE_FILE_NAME, COMPOSED_FILE_NAMES
from generator.settings.logger import get_logger

logger = get_logger(__name__)

GIT_COMMAND_BASE = "git -C"
GIT_LIST_FILES_ARGS = ("ls-files", "-z", "--cached", "--others", "--exclude-standard")
GIT_LIST_DELETED_FILES_ARGS = ("ls-files", "-z", "--deleted")

EXCLUDED_FULL_FILES = {Path(COMPOSE_FILE_NAME)}


PACK_DIR_DEPTH = 2


class Planner:
    """
    Tutaj powstaje plan generacji.
    Planner przekłada język konfiguracji na docelowy plan wykonania, używający już konkretnych zasobów.
    Ta sama znormalizowana konfiguracja i te same template packi dają zawsze ten sam plan.
    """

    def __init__(self, config: NormalizedConfig, available_packs: dict[str, TemplatePack]) -> None:
        self.config = config
        self.available_packs = available_packs

    def _execute_command(self, target_dir: Path, command_args: tuple[str, ...], project_part: ProjectPart | None = None) -> set[Path]:
        """
        Uruchamia komendę gita w podanym katalogu i zwraca zbiór plików, które wypisała, a z podaną częścią tylko pliki z jej katalogu.
        Brak gita i katalog poza repozytorium gita kończą się błędem GitError, a nie surowym wyjątkiem z subprocess.
        """
        pathspec = [str(project_part)] if project_part is not None else []
        command = ["git", "-C", str(target_dir), *command_args, "--", *pathspec]

        try:
            result = subprocess.run(command, capture_output=True, check=True, encoding="utf-8")
        except FileNotFoundError as error:
            raise GitError("git is not installed or not available in PATH") from error
        except subprocess.CalledProcessError as error:
            raise GitError(f"command failed in {target_dir}: {error.stderr.strip()}") from error

        return {Path(path) for path in result.stdout.split("\0") if path}

    def _list_files(self, target_dir: Path, excluded: set[Path] | None = None, project_part: ProjectPart | None = None) -> list[Path]:
        """
        Wywołuje dwie komendy:
        - wypisującą pliki obserwowane przez gita dla odpowiednich części projektu
        - wypisującą tylko usunięte pliki obserwowane przez gita dla odpowiednich części projektu
        Następnie tworzy zbiór plików w podanym katalogu wypisaną przez pierwszą komendę i odejmuje
        od niego zbiór plików wypisanych przez drugą komendę oraz zbiór plików wyłączonych z kopiowania.
        Zwraca ostateczną listę plików ze zbioru.
        """
        excluded_files = {project_part / file for file in excluded} if excluded is not None and project_part is not None else set()
        files_to_keep = self._execute_command(target_dir, GIT_LIST_FILES_ARGS, project_part)
        files_to_exclude = self._execute_command(target_dir, GIT_LIST_DELETED_FILES_ARGS, project_part)

        return sorted(files_to_keep - files_to_exclude - excluded_files)

    def _get_full_files(self) -> Mapping[ProjectPart, SourceFiles]:
        """
        Zbiera pliki całościowe wybranych template packów razem z katalogiem template, z którego pochodzi każda część.
        Plikami całościowymi są pliki z katalogów części, które git śledzi, oraz nowe pliki, których git nie ignoruje, bez plików usuniętych z dysku.
        Katalogiem części jest katalog template packa, który jest jej właścicielem, więc część database pochodzi z packa backend-db.
        Lista jest posortowana, żeby plan był zawsze taki sam.
        """
        project_parts_path: dict[ProjectPart, Path] = {}
        project_parts_path[ProjectPart.FRONTEND] = self.available_packs[self.config.frontend].path
        project_parts_path[ProjectPart.BACKEND] = self.available_packs[self.config.backend].path
        if ProjectPart.DATABASE in self.config.ports:
            project_parts_path[ProjectPart.DATABASE] = self.available_packs[self.config.backend].path

        result_source_files: dict[ProjectPart, SourceFiles] = {}
        for project_part, project_part_path in project_parts_path.items():
            result_source_files[project_part] = SourceFiles(source_dir=project_part_path, files=self._list_files(project_part_path, EXCLUDED_FULL_FILES, project_part))

        return result_source_files

    def _get_contribution_files(self) -> Mapping[TemplatePackType, SourceFiles]:
        """
        Zbiera contributions wybranych template packów, z których powstają pliki składane w roocie projektu, razem z katalogiem contributions każdego packa.
        Plik, który nie jest żadnym z plików składanych, kończy planowanie błędem InvalidTemplatePackError z nazwą packa.
        Nazwy są porównywane jako tekst, bo na Windowsie Path("readme.md") jest równe Path("README.md").
        """
        template_packs: dict[TemplatePackType, TemplatePack] = {}
        template_packs[TemplatePackType.FRONTEND] = self.available_packs[self.config.frontend]
        template_packs[TemplatePackType.BACKEND_DB] = self.available_packs[self.config.backend]

        result_source_files: dict[TemplatePackType, SourceFiles] = {}
        for template_pack_type, template_pack in template_packs.items():
            template_pack_contributions_dir = template_pack.path.parent / TEMPLATE_PACK_CONTRIBUTIONS_NAME
            contribution_files = self._list_files(template_pack_contributions_dir)

            unknown_files = [file.as_posix() for file in contribution_files if file.as_posix() not in COMPOSED_FILE_NAMES]
            if unknown_files:
                raise InvalidTemplatePackError(template_pack.name, f"Unknown contribution files in /{TEMPLATE_PACK_CONTRIBUTIONS_NAME}: {', '.join(unknown_files)}")

            result_source_files[template_pack_type] = SourceFiles(source_dir=template_pack_contributions_dir, files=contribution_files)

        return result_source_files

    def create_generation_plan(self) -> GenerationPlan:
        """Buduje plan generacji ze znormalizowanej konfiguracji i wybranych template packów."""

        generation_plan = GenerationPlan(
            project_dir=self.config.project.output_dir / self.config.project.name,
            frontend_template_pack=self.available_packs[self.config.frontend],
            backend_template_pack=self.available_packs[self.config.backend],
            full_files=self._get_full_files(),
            contribution_files=self._get_contribution_files(),
            ports=self.config.ports,
            envs=self.config.envs,
        )

        logger.debug("Generation plan created: \n%s", yaml.dump(generation_plan.model_dump(mode="json"), sort_keys=False, allow_unicode=True))

        return generation_plan

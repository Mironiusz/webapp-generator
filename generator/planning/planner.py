from collections.abc import Mapping
from pathlib import Path

import yaml

from generator.common.commands import run_command
from generator.common.errors import GeneratorError, GitError, InvalidTemplatePackError
from generator.common.schema import ProjectPart
from generator.configuration.schema import NormalizedConfig
from generator.planning.schema import GenerationPlan, SourceFiles
from generator.registry.resolver import TEMPLATE_PACK_CONTRIBUTIONS_NAME
from generator.registry.schema import TemplatePack, TemplatePackType
from generator.settings.config import COMPOSE_FILE_NAME, COMPOSED_FILE_NAMES
from generator.settings.logger import get_logger

logger = get_logger(__name__)

GIT_LIST_FILES_ARGS = ("ls-files", "-z", "--cached", "--others", "--exclude-standard")
GIT_LIST_DELETED_FILES_ARGS = ("ls-files", "-z", "--deleted")

EXCLUDED_FULL_FILES = {Path(COMPOSE_FILE_NAME)}


class Planner:
    """
    Przekłada znormalizowaną konfigurację na plan generacji.
    Ta sama konfiguracja i te same template packi dają zawsze ten sam plan.
    """

    def __init__(self, config: NormalizedConfig, available_packs: dict[str, TemplatePack]) -> None:
        self.config = config
        self.available_packs = available_packs

    def _execute_command(self, target_dir: Path, command_args: tuple[str, ...], project_part: ProjectPart | None = None) -> set[Path]:
        """Uruchamia gita w podanym katalogu i zwraca pliki, które wypisał."""
        pathspec = [str(project_part)] if project_part is not None else []
        command = ["git", "-C", str(target_dir), *command_args, "--", *pathspec]

        try:
            output = run_command(command)
        except GeneratorError as error:
            raise GitError(str(error)) from error

        return {Path(path) for path in output.split("\0") if path}

    def _list_files(self, target_dir: Path, excluded: set[Path] | None = None, project_part: ProjectPart | None = None) -> list[Path]:
        """Zwraca posortowane pliki, których git nie ignoruje, bez usuniętych z dysku."""
        excluded_files = {project_part / file for file in excluded} if excluded is not None and project_part is not None else set()
        files_to_keep = self._execute_command(target_dir, GIT_LIST_FILES_ARGS, project_part)
        files_to_exclude = self._execute_command(target_dir, GIT_LIST_DELETED_FILES_ARGS, project_part)

        return sorted(files_to_keep - files_to_exclude - excluded_files)

    def _get_full_files(self) -> Mapping[ProjectPart, SourceFiles]:
        """
        Zbiera pliki całościowe każdej części projektu (11.4).
        docker-compose.yml części pomija, bo służy tylko do pracy nad packiem.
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
        Zbiera contributions wybranych template packów.
        Nazwy porównuje jako tekst, bo na Windowsie Path nie rozróżnia wielkości liter.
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

from collections.abc import Mapping
from pathlib import Path

from generator.common.schema import EnvName, EnvValue, Port, ProjectPart, StrictModel
from generator.registry.schema import TemplatePack, TemplatePackType


class SourceFiles(StrictModel):
    """Pliki z jednego katalogu template packa, ze ścieżkami względnymi od niego."""

    source_dir: Path
    files: list[Path]


class GenerationPlan(StrictModel):
    """
    Plan generacji, czyli parametry dla kroków pipeline'u.
    Plików, które tworzy sam generator, np. .env, nie wymienia.
    """

    project_dir: Path
    frontend_template_pack: TemplatePack
    backend_template_pack: TemplatePack
    full_files: Mapping[ProjectPart, SourceFiles]
    contribution_files: Mapping[TemplatePackType, SourceFiles]
    ports: Mapping[ProjectPart, Port]
    envs: Mapping[ProjectPart, Mapping[EnvName, EnvValue]]

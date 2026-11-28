from typing import Any

from generator.configuration.schema import NormalizedConfig
from generator.planning.planner import Planner
from generator.planning.schema import GenerationPlan
from generator.registry.schema import TemplatePack


def create_plan(normalized_config_data: dict[str, Any], available_packs: dict[str, TemplatePack]) -> GenerationPlan:
    """Tworzy plan generacji z danych znormalizowanej konfiguracji i rejestru template packów, tak jak robi to generator po walidacji."""
    return Planner(NormalizedConfig.model_validate(normalized_config_data), available_packs).create_generation_plan()


def get_full_files(plan: GenerationPlan) -> dict[str, set[str]]:
    """Zwraca pliki całościowe planu jako zbiory ścieżek z ukośnikami /, żeby dało się je porównać ze zwykłymi danymi testu niezależnie od kolejności i systemu."""
    return {str(part): {path.as_posix() for path in source_files.files} for part, source_files in plan.full_files.items()}

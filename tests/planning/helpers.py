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


def get_contribution_files(plan: GenerationPlan) -> dict[str, set[str]]:
    """Zwraca contributions planu jako zbiory nazw z ukośnikami /, pogrupowane po typie packa, tak samo jak get_full_files."""
    return {str(pack_type): {path.as_posix() for path in source_files.files} for pack_type, source_files in plan.contribution_files.items()}


def create_contribution_files(template_pack: TemplatePack, names: list[str]) -> None:
    """Tworzy w katalogu contributions packa nowe pliki pod podanymi nazwami, których git jeszcze nie zna, ale ich nie ignoruje."""
    for name in names:
        file_path = template_pack.path.parent / "contributions" / name
        file_path.parent.mkdir(parents=True, exist_ok=True)
        file_path.write_text(name, encoding="utf-8")

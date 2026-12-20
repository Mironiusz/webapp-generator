from typing import Self

from generator.common.errors import GeneratorError, PipelineError
from generator.common.schema import ProjectPart
from generator.pipeline.schema import PipelineStep
from generator.pipeline.steps.step_1 import Step1
from generator.pipeline.steps.step_2 import Step2
from generator.pipeline.steps.step_3 import Step3
from generator.pipeline.steps.step_4 import Step4
from generator.pipeline.steps.step_5 import Step5
from generator.pipeline.steps.step_6 import Step6
from generator.pipeline.steps.step_7 import Step7
from generator.pipeline.steps.step_8 import Step8
from generator.pipeline.steps.step_9 import Step9
from generator.pipeline.steps.step_10 import Step10
from generator.pipeline.steps.step_11 import Step11
from generator.pipeline.steps.step_12 import Step12
from generator.pipeline.steps.step_13 import Step13
from generator.pipeline.steps.step_14 import Step14
from generator.planning.schema import GenerationPlan
from generator.registry.schema import TemplatePackType
from generator.settings.logger import get_logger

logger = get_logger(__name__)


class Pipeline:
    """
    Stała lista kroków generacji, wykonywanych po kolei (7.2).
    Decyzja, czy przejść do kolejnego kroku, należy do core.
    """

    def __init__(self, generation_plan: GenerationPlan):
        self.generation_plan = generation_plan
        self.steps: list[PipelineStep] = []
        self.current_step = 0
        self.project_dir_ready = False
        self.max_step: int
        self._init_steps()

    def __iter__(self) -> Self:
        return self

    def __next__(self) -> int:
        """
        Wykonuje kolejny krok i zwraca jego numer, liczony od 1.
        Po błędzie current_step zostaje na ostatnim ukończonym kroku.
        """
        if self.current_step >= self.max_step:
            raise StopIteration

        current_pipeline_step = self.steps[self.current_step]
        current_step_human_index = self.current_step + 1

        logger.info("Running step %i: %s", current_step_human_index, current_pipeline_step.name)

        try:
            current_pipeline_step.run()
        except GeneratorError as e:
            raise PipelineError(current_step_human_index, current_pipeline_step.name, str(e)) from e

        self.current_step += 1

        return self.current_step

    def _init_steps(self) -> None:
        self.steps.append(PipelineStep("Prepare staging", self._step_1_prepare_staging))
        self.steps.append(PipelineStep("Copy full files", self._step_2_render_full_files))
        self.steps.append(PipelineStep("Write env files", self._step_3_handle_env_files))
        self.steps.append(PipelineStep("Compose contribution files", self._step_4_compose_contribution_files))
        self.steps.append(PipelineStep("Build images", self._step_5_build_images))
        self.steps.append(PipelineStep("Start project", self._step_6_start_project))
        self.steps.append(PipelineStep("Check services health", self._step_7_check_services_health))
        self.steps.append(PipelineStep("Run API contract tests", self._step_8_run_api_contract_tests))
        self.steps.append(PipelineStep("Run project tests", self._step_9_run_project_tests))
        self.steps.append(PipelineStep("Run integration and happy path tests", self._step_10_run_integration_and_happy_path_tests))
        self.steps.append(PipelineStep("Stop project", self._step_11_stop_project))
        self.steps.append(PipelineStep("Copy project to temporary directory", self._step_12_copy_to_temp_dir))
        self.steps.append(PipelineStep("Rename copy to project directory", self._step_13_rename_to_project_dir))
        self.steps.append(PipelineStep("Remove staging", self._step_14_remove_staging))
        self.max_step = len(self.steps)

    def _step_1_prepare_staging(self) -> None:
        """Sprząta po poprzednim runie i tworzy pusty staging."""
        Step1().prepare_staging()

    def _step_2_render_full_files(self) -> None:
        """Kopiuje pliki całościowe z template packów."""
        Step2(self.generation_plan.full_files).copy_full_files()

    def _step_3_handle_env_files(self) -> None:
        """Zapisuje pliki środowiskowe projektu."""
        Step3(self.generation_plan.ports, self.generation_plan.envs).write_env_files()

    def _step_4_compose_contribution_files(self) -> None:
        """Składa pliki z contributions i zapisuje .gitignore."""
        template_packs = {TemplatePackType.FRONTEND: self.generation_plan.frontend_template_pack, TemplatePackType.BACKEND_DB: self.generation_plan.backend_template_pack}
        Step4(self.generation_plan.contribution_files, template_packs).write_composed_files()

    def _step_5_build_images(self) -> None:
        """Buduje obrazy przez Docker Compose."""
        Step5().build_images()

    def _step_6_start_project(self) -> None:
        """Uruchamia projekt przez Docker Compose."""
        Step6().start_project()

    def _step_7_check_services_health(self) -> None:
        """Sprawdza, czy projekt poprawnie wystartował."""
        Step7().check_services_health()

    def _step_8_run_api_contract_tests(self) -> None:
        """Uruchamia testy kontraktu HTTP API na działającym backendzie."""
        Step8(self.generation_plan.ports[ProjectPart.BACKEND]).run_api_contract_tests()

    def _step_9_run_project_tests(self) -> None:
        """Uruchamia testy frontendu i backendu."""
        Step9().run_project_tests()

    def _step_10_run_integration_and_happy_path_tests(self) -> None:
        """Uruchamia testy integracyjne i test happy path."""
        Step10().run_integration_and_happy_path_tests()

    def _step_11_stop_project(self) -> None:
        """Zatrzymuje projekt i usuwa jego zasoby Dockera."""
        Step11().stop_project()

    def _step_12_copy_to_temp_dir(self) -> None:
        """Kopiuje projekt do katalogu tymczasowego w katalogu docelowym."""
        Step12(self.generation_plan.project_dir).copy_project_to_temp()

    def _step_13_rename_to_project_dir(self) -> None:
        """Zmienia nazwę kopii na katalog projektu."""
        Step13(self.generation_plan.project_dir).rename_to_project_dir()
        self.project_dir_ready = True

    def _step_14_remove_staging(self) -> None:
        """Usuwa katalog stagingu."""
        Step14().remove_staging()

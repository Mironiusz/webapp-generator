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
    Pipeline jest stałą listą kroków wykonywanych po kolei. Kroki dostają parametry z planu generacji. Decyzja, czy przejść dalej, podejmowana jest przez core.
    Odpowiedzialności pipeline'u:

    - definicja listy kroków
    - wykonywanie poszczególnych kroków
    - zwracanie wyniku kroku do core

    Pipeline wykonuje też krok finalizacji, ale decyzja, czy do niego dojść, należy do core.
    Kroki niczego nie zwracają, a błąd zgłaszają wyjątkiem.

    Kroki pipeline'u:
    1. Cleanup pozostałości poprzedniego runa i utworzenie pustego katalogu stagingu.
    2. Skopiowanie plików całościowych z template packów.
    3. Zapis plików .env z wartościami ze znormalizowanej konfiguracji, podmiana tokenów portów w .env.local.example i utworzenie .env.local.
    4. Złożenie plików składanych z contributions i zapis stałego .gitignore w roocie projektu.
    5. Zbudowanie obrazów przez Docker Compose.
    6. Uruchomienie projektu przez Docker Compose.
    7. Sprawdzenie, czy jednorazowe usługi inicjalizujące zakończyły się kodem 0, a backend osiągnął stan healthy.
    8. Uruchomienie testów kontraktu HTTP API na działającym backendzie.
    9. Uruchomienie testów frontendu i backendu.
    10. Uruchomienie testów integracyjnych frontend-backend i testu happy path.
    11. Zatrzymanie projektu i usunięcie jego zasobów Dockera.
    12. Zapis ścieżki kopii tymczasowej w stagingu i kopia projektu do katalogu tymczasowego w katalogu docelowym.
    13. Zmiana nazwy kopii na katalog projektu.
    14. Usunięcie katalogu stagingu.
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
        Wykonuje kolejny krok i zwraca jego numer, liczony od 1 jak w liście kroków.
        Przed krokiem loguje jego numer i nazwę.
        GeneratorError z kroku zamienia na PipelineError, a inne wyjątki przepuszcza.
        Jeśli krok rzuci błąd, current_step pozostaje równy liczbie ukończonych kroków.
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
        self.steps.append(PipelineStep("Run integration and happy path tests", self._step_10_run_happy_path_test))
        self.steps.append(PipelineStep("Stop project", self._step_11_stop_project))
        self.steps.append(PipelineStep("Copy project to temporary directory", self._step_12_copy_to_temp_dir))
        self.steps.append(PipelineStep("Rename copy to project directory", self._step_13_rename_to_project_dir))
        self.steps.append(PipelineStep("Remove staging", self._step_14_remove_staging))
        self.max_step = len(self.steps)

    def _step_1_prepare_staging(self) -> None:
        """
        Cleanup pozostałości poprzedniego runa i utworzenie pustego katalogu stagingu.
        """
        Step1().prepare_staging()

    def _step_2_render_full_files(self) -> None:
        """
        Skopiowanie plików całościowych z template packów.
        """
        Step2(self.generation_plan.full_files).copy_full_files()

    def _step_3_handle_env_files(self) -> None:
        """
        Zapis plików .env z wartościami ze znormalizowanej konfiguracji, podmiana tokenów portów w .env.local.example i utworzenie .env.local.
        """
        Step3(self.generation_plan.ports, self.generation_plan.envs).write_env_files()

    def _step_4_compose_contribution_files(self) -> None:
        """
        Złożenie plików składanych z contributions i zapis stałego .gitignore w roocie projektu.
        """
        template_packs = {TemplatePackType.FRONTEND: self.generation_plan.frontend_template_pack, TemplatePackType.BACKEND_DB: self.generation_plan.backend_template_pack}
        Step4(self.generation_plan.contribution_files, template_packs).write_composed_files()

    def _step_5_build_images(self) -> None:
        """
        Zbudowanie obrazów przez Docker Compose.
        """
        Step5().build_images()

    def _step_6_start_project(self) -> None:
        """
        Uruchomienie projektu przez Docker Compose.
        """
        Step6().start_project()

    def _step_7_check_services_health(self) -> None:
        """
        Sprawdzenie, czy jednorazowe usługi inicjalizujące zakończyły się kodem 0, a backend osiągnął stan healthy.
        """
        Step7().check_services_health()

    def _step_8_run_api_contract_tests(self) -> None:
        """
        Uruchomienie testów kontraktu HTTP API na działającym backendzie.
        """
        Step8(self.generation_plan.ports[ProjectPart.BACKEND]).run_api_contract_tests()

    def _step_9_run_project_tests(self) -> None:
        """
        Uruchomienie testów frontendu i backendu.
        """
        Step9().run_project_tests()

    def _step_10_run_happy_path_test(self) -> None:
        """
        Uruchomienie testów integracyjnych frontend-backend i testu happy path.
        """
        Step10().run_integration_and_happy_path_tests()

    def _step_11_stop_project(self) -> None:
        """
        Zatrzymanie projektu i usunięcie jego zasobów Dockera.
        """
        Step11().stop_project()

    def _step_12_copy_to_temp_dir(self) -> None:
        """
        Zapis ścieżki kopii tymczasowej w stagingu i kopia projektu do katalogu tymczasowego w katalogu docelowym.
        Ścieżka jest zapisywana przed kopią, żeby cleanup znalazł częściową kopię także po zabiciu procesu.
        """
        Step12(self.generation_plan.project_dir).copy_project_to_temp()

    def _step_13_rename_to_project_dir(self) -> None:
        """
        Zmiana nazwy kopii na katalog projektu.
        """
        Step13(self.generation_plan.project_dir).rename_to_project_dir()
        self.project_dir_ready = True

    def _step_14_remove_staging(self) -> None:
        """
        Usunięcie katalogu stagingu.
        """
        Step14().remove_staging()

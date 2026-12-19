import time

from generator.common.compose import run_compose
from generator.common.errors import GeneratorError
from generator.settings.config import BACKEND_HEALTHY_TIMEOUT_SECONDS, STAGING_DIR
from generator.settings.logger import get_logger

logger = get_logger(__name__)


class Step7:
    """Zarządza wykonaniem kroku 7: sprawdzenie, czy jednorazowe usługi inicjalizujące zakończyły się kodem 0, a backend osiągnął stan healthy."""

    def _wait_for_backend(self) -> None:
        """
        Czeka, aż usługa backend w projekcie Docker Compose stagingu osiągnie stan healthy.
        Niczego nie uruchamia ponownie, żeby nie ukryć backendu, który pada przy pierwszym starcie.
        Backend, który się zakończył, jest unhealthy, nie ma healthchecku albo przekroczył limit czasu, zgłasza jako GeneratorError z przyczyną.
        """
        deadline = time.monotonic() + BACKEND_HEALTHY_TIMEOUT_SECONDS
        while True:
            response = run_compose(STAGING_DIR, "ps", "-a", "--format", "{{.State}} {{.Health}} {{.ExitCode}}", "backend").strip()
            if response == "running healthy 0":
                return
            elif response == "running starting 0":
                if time.monotonic() >= deadline:
                    raise GeneratorError(f"Backend did not become healthy within {BACKEND_HEALTHY_TIMEOUT_SECONDS} seconds")
                time.sleep(1)
            elif not response:
                raise GeneratorError("Backend container does not exist")
            else:
                raise GeneratorError(f"Backend is not healthy (state, health, exit code): {response}")

    def _check_exit_codes(self) -> None:
        """
        Sprawdza, czy każda zakończona usługa projektu Docker Compose stagingu ma kod wyjścia 0.
        Obejmuje wszystkie zakończone usługi, bo template pack nazywa usługi inicjalizujące dowolnie.
        Inny kod zgłasza jako GeneratorError z nazwą usługi i tym kodem.
        """
        response = run_compose(STAGING_DIR, "ps", "-a", "--status", "exited", "--format", "{{.Service}} {{.ExitCode}}")
        for line in response.splitlines():
            service, exit_code = line.split()
            if exit_code != "0":
                raise GeneratorError(f"Service {service} exited with code {exit_code}")

    def check_services_health(self) -> None:
        """
        Czeka na backend w stanie healthy, a potem sprawdza kody wyjścia zakończonych usług.
        Kolejność ma znaczenie, bo backend startuje dopiero po zakończeniu usług inicjalizujących.
        """
        self._wait_for_backend()
        self._check_exit_codes()
        logger.info("Containers are healthy")

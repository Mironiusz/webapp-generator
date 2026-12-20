import time

from generator.common.compose import run_compose
from generator.common.errors import GeneratorError
from generator.settings.config import BACKEND_HEALTHY_TIMEOUT_SECONDS, STAGING_DIR
from generator.settings.logger import get_logger

logger = get_logger(__name__)


class Step7:
    """Krok 7: sprawdzenie, czy backend jest healthy, a usługi inicjalizujące skończyły się kodem 0."""

    def _wait_for_backend(self) -> None:
        """
        Czeka, aż backend będzie healthy.
        Nie uruchamia go ponownie, żeby nie ukryć błędu przy pierwszym starcie.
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
        Sprawdza, czy zakończone usługi mają kod wyjścia 0.
        Bierze wszystkie, bo template pack nazywa usługi inicjalizujące dowolnie.
        """
        response = run_compose(STAGING_DIR, "ps", "-a", "--status", "exited", "--format", "{{.Service}} {{.ExitCode}}")
        for line in response.splitlines():
            service, exit_code = line.split()
            if exit_code != "0":
                raise GeneratorError(f"Service {service} exited with code {exit_code}")

    def check_services_health(self) -> None:
        """
        Czeka na backend, a potem sprawdza kody wyjścia usług.
        Kolejność ma znaczenie, bo backend startuje dopiero po usługach inicjalizujących.
        """
        self._wait_for_backend()
        self._check_exit_codes()
        logger.info("Containers are healthy")

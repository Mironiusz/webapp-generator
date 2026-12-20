import sys

from generator.common.commands import run_command
from generator.common.schema import Port
from generator.settings.config import CONTRACTS_PATH
from generator.settings.logger import get_logger

logger = get_logger(__name__)


class Step8:
    """Zarządza wykonaniem kroku 8: uruchomienie testów kontraktu HTTP API na działającym backendzie."""

    def __init__(self, backend_port: Port):
        self.backend_port = backend_port

    def run_api_contract_tests(self) -> None:
        """
        Uruchamia na działającym backendzie stagingu testy kontraktu HTTP API z katalogu contracts generatora.
        Testy są takie same dla każdego backendu, więc dostają tylko jego adres z portem z planu generacji.
        Uruchamia je tym samym Pythonem, na którym działa generator, bo tylko on na pewno ma ich zależności.
        Nieudane testy zgłasza jako GeneratorError z przyczyną.
        """
        command = [sys.executable, "-X", "utf8", "-m", "pytest", str(CONTRACTS_PATH), f"--backend-url=http://127.0.0.1:{self.backend_port}"]
        logger.debug("Running %s", " ".join(command))
        output = run_command(command)
        logger.debug("Pytest output: %s", output.strip())
        logger.info("HTTP API contract tests passed")

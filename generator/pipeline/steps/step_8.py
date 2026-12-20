import sys

from generator.common.commands import run_command
from generator.common.schema import Port
from generator.settings.config import CONTRACTS_PATH
from generator.settings.logger import get_logger

logger = get_logger(__name__)


class Step8:
    """Krok 8: testy kontraktu HTTP API na działającym backendzie."""

    def __init__(self, backend_port: Port):
        self.backend_port = backend_port

    def run_api_contract_tests(self) -> None:
        """
        Uruchamia testy z katalogu contracts na backendzie ze stagingu.
        Używa Pythona generatora, bo tylko on na pewno ma ich zależności.
        """
        command = [sys.executable, "-X", "utf8", "-m", "pytest", str(CONTRACTS_PATH), f"--backend-url=http://127.0.0.1:{self.backend_port}"]
        logger.debug("Running %s", " ".join(command))
        output = run_command(command)
        logger.debug("Pytest output: %s", output.strip())
        logger.info("HTTP API contract tests passed")

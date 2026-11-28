import re
from collections.abc import Mapping
from pathlib import Path

from generator.common.errors import GeneratorError
from generator.common.schema import EnvName, EnvValue, Port, ProjectPart
from generator.settings.config import STAGING_DIR
from generator.settings.logger import get_logger

logger = get_logger(__name__)

ENV_FILE_NAME = ".env"
ENV_EXAMPLE_FILE_NAME = ".env.example"
ENV_LOCAL_FILE_NAME = ".env.local"
ENV_LOCAL_EXAMPLE_FILE_NAME = ".env.local.example"


class Step3:
    """
    Zarządza wykonaniem kroku 3: zapis plików .env z wartościami ze znormalizowanej konfiguracji, podmiana tokenów portów w .env.local.example i utworzenie .env.local.
    Krok tworzy w stagingu:

    - główny .env i .env.example w roocie projektu, z portami części projektu
    - .env każdej części z jej sekretami, pusty, gdy część nie ma sekretów
    - .env.local.example z podmienionymi tokenami portów i .env.local jako jego kopię, w każdej części, która ma .env.local.example

    Plików .env.example części krok nie zmienia, bo kopiuje je krok 2.
    Jeśli po podmianie w .env.local.example zostanie jakikolwiek {{...}}, krok kończy się błędem.
    """

    def __init__(self, ports: Mapping[ProjectPart, Port], envs: Mapping[ProjectPart, Mapping[EnvName, EnvValue]]):
        self.ports = ports
        self.envs = envs

    def _get_port_name(self, project_part: ProjectPart) -> str:
        """Zwraca nazwę portu części, np. BACKEND_PORT, wspólną dla głównego .env i tokenów portów."""
        return f"{project_part.upper()}_PORT"

    def _format_env(self, env: Mapping[str, str]) -> str:
        """Składa zmienne w treść pliku .env, po jednej linii NAZWA=wartość."""
        file_content = ""
        for key, value in env.items():
            file_content += f"{key}={value}\n"

        return file_content

    def _read_file(self, source_path: Path) -> str:
        """
        Czyta plik ze stagingu.
        Błąd systemu plików zgłasza jako GeneratorError ze ścieżką pliku.
        """
        try:
            with open(source_path, encoding="utf-8") as f:
                return f.read()
        except (OSError, UnicodeDecodeError) as e:
            raise GeneratorError(f"Could not read {source_path}: {e}") from e

    def _write_file(self, content: str, target_path: Path) -> None:
        """
        Zapisuje treść do pliku w stagingu.
        Końce linii są zawsze LF, żeby wynik nie zależał od systemu.
        Błąd systemu plików zgłasza jako GeneratorError ze ścieżką pliku.
        """
        try:
            with open(target_path, encoding="utf-8", mode="w", newline="\n") as f:
                f.write(content)
        except OSError as e:
            raise GeneratorError(f"Could not write to {target_path}: {e}") from e

    def _write_root_env_files(self) -> None:
        """Zapisuje w roocie projektu główny .env i .env.example z portami części projektu."""
        env = {self._get_port_name(project_part): str(port) for project_part, port in self.ports.items()}
        env_content = self._format_env(env)

        self._write_file(env_content, STAGING_DIR / ENV_EXAMPLE_FILE_NAME)
        self._write_file(env_content, STAGING_DIR / ENV_FILE_NAME)

    def _write_part_env_files(self) -> None:
        """Zapisuje .env każdej części z jej sekretami, a pusty, gdy część nie ma sekretów."""
        for project_part, part_env in self.envs.items():
            env_content = self._format_env({key: value.get_secret_value() for key, value in part_env.items()})
            self._write_file(env_content, STAGING_DIR / project_part / ENV_FILE_NAME)

    def _replace_port_tokens(self, content: str) -> str:
        """Podmienia tokeny portów w treści .env.local.example na porty części projektu."""
        for project_part, port in self.ports.items():
            token = "{{" + self._get_port_name(project_part) + "}}"
            content = content.replace(token, str(port))

        return content

    def _write_local_env_files(self) -> None:
        """
        W każdej części, która ma w stagingu .env.local.example, zapisuje go z podmienionymi tokenami portów i tworzy .env.local jako jego kopię.
        Część bez .env.local.example nie dostaje .env.local.
        Pozostały po podmianie {{...}} kończy się błędem GeneratorError z tym tokenem i ścieżką pliku, bo oznacza literówkę albo token części, której nie ma w projekcie.
        """
        for project_part in self.ports:
            env_local_example_path = STAGING_DIR / project_part / ENV_LOCAL_EXAMPLE_FILE_NAME
            env_local_path = STAGING_DIR / project_part / ENV_LOCAL_FILE_NAME
            if env_local_example_path.is_file():
                env_content = self._read_file(env_local_example_path)
                replaced = self._replace_port_tokens(env_content)

                leftover_tokens = re.findall(r"\{\{.*?\}\}", replaced)
                if leftover_tokens:
                    raise GeneratorError(f"Unknown port tokens {', '.join(leftover_tokens)} in {env_local_example_path}")

                self._write_file(replaced, env_local_example_path)
                self._write_file(replaced, env_local_path)

    def write_env_files(self) -> None:
        """Zapisuje w stagingu wszystkie pliki środowiskowe projektu."""
        self._write_root_env_files()
        self._write_part_env_files()
        self._write_local_env_files()
        logger.info("Saved .env files with config values, setting ports, wrote env files")

import re
from collections.abc import Mapping

from generator.common.errors import GeneratorError
from generator.common.files import read_text_file, write_text_file
from generator.common.schema import EnvName, EnvValue, Port, ProjectPart
from generator.settings.config import ENV_EXAMPLE_FILE_NAME, ENV_FILE_NAME, ENV_LOCAL_EXAMPLE_FILE_NAME, ENV_LOCAL_FILE_NAME, STAGING_DIR
from generator.settings.logger import get_logger

logger = get_logger(__name__)


class Step3:
    """
    Krok 3: zapis plików środowiskowych w stagingu.
    Plików .env.example części nie zmienia, bo kopiuje je krok 2.
    """

    def __init__(self, ports: Mapping[ProjectPart, Port], envs: Mapping[ProjectPart, Mapping[EnvName, EnvValue]]):
        self.ports = ports
        self.envs = envs

    def _get_port_name(self, project_part: ProjectPart) -> str:
        """Zwraca nazwę portu części, np. BACKEND_PORT."""
        return f"{project_part.upper()}_PORT"

    def _format_env(self, env: Mapping[str, str]) -> str:
        """Składa zmienne w treść pliku .env."""
        file_content = ""
        for key, value in env.items():
            file_content += f"{key}={value}\n"

        return file_content

    def _write_root_env_files(self) -> None:
        """Zapisuje w roocie projektu .env i .env.example z portami części."""
        env = {self._get_port_name(project_part): str(port) for project_part, port in self.ports.items()}
        env_content = self._format_env(env)

        write_text_file(env_content, STAGING_DIR / ENV_EXAMPLE_FILE_NAME)
        write_text_file(env_content, STAGING_DIR / ENV_FILE_NAME)

    def _write_part_env_files(self) -> None:
        """Zapisuje .env każdej części z jej sekretami, nawet pusty."""
        for project_part, part_env in self.envs.items():
            env_content = self._format_env({key: value.get_secret_value() for key, value in part_env.items()})
            write_text_file(env_content, STAGING_DIR / project_part / ENV_FILE_NAME)

    def _replace_port_tokens(self, content: str) -> str:
        """Podmienia tokeny portów, np. {{BACKEND_PORT}}, na porty z konfiguracji."""
        for project_part, port in self.ports.items():
            token = "{{" + self._get_port_name(project_part) + "}}"
            content = content.replace(token, str(port))

        return content

    def _write_local_env_files(self) -> None:
        """
        Podmienia porty w .env.local.example i zapisuje jego kopię jako .env.local.
        Nieznany token to błąd, bo oznacza literówkę albo część, której nie ma w projekcie.
        """
        for project_part in self.ports:
            env_local_example_path = STAGING_DIR / project_part / ENV_LOCAL_EXAMPLE_FILE_NAME
            env_local_path = STAGING_DIR / project_part / ENV_LOCAL_FILE_NAME
            if env_local_example_path.is_file():
                env_content = read_text_file(env_local_example_path)
                replaced = self._replace_port_tokens(env_content)

                leftover_tokens = re.findall(r"\{\{.*?\}\}", replaced)
                if leftover_tokens:
                    raise GeneratorError(f"Unknown port tokens {', '.join(leftover_tokens)} in {env_local_example_path}")

                write_text_file(replaced, env_local_example_path)
                write_text_file(replaced, env_local_path)

    def write_env_files(self) -> None:
        """Zapisuje w stagingu wszystkie pliki środowiskowe projektu."""
        self._write_root_env_files()
        self._write_part_env_files()
        self._write_local_env_files()
        logger.info("Saved .env files with config values, setting ports, wrote env files")

import logging
from pathlib import Path

BASE_LOGGER_NAME = "generator"

CONSOLE_LOG_LEVEL = logging.INFO
FILE_LOG_LEVEL = logging.DEBUG


COMMAND_ERROR_STDOUT_LINES = 20

ROOT_PATH = Path(__file__).resolve().parents[2]

LOG_FILE_PATH = ROOT_PATH / Path("log/generator.log")

TEMPLATE_PACKS_PATH = ROOT_PATH / "template_packs"

CONTRACTS_PATH = ROOT_PATH / "contracts"

STAGING_DIR = ROOT_PATH / "TEMP" / "staging"

STAGING_COMPOSE_PROJECT_NAME = "1-webapp-gen-staging"

BACKEND_HEALTHY_TIMEOUT_SECONDS = 120

COMPOSE_FILE_NAME = "docker-compose.yml"

README_FILE_NAME = "README.md"

COMPOSED_FILE_NAMES = (COMPOSE_FILE_NAME, README_FILE_NAME)

ENV_FILE_NAME = ".env"
ENV_EXAMPLE_FILE_NAME = ".env.example"
ENV_LOCAL_FILE_NAME = ".env.local"
ENV_LOCAL_EXAMPLE_FILE_NAME = ".env.local.example"

GITIGNORE_FILE_NAME = ".gitignore"
GITIGNORE_PATTERNS = (ENV_FILE_NAME, ENV_LOCAL_FILE_NAME)

STAGING_METADATA_FILE_NAME = "meta.json"

METADATA_TEMP_DIR_NAME = "temp_dir"

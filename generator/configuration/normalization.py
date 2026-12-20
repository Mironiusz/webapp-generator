import secrets
from collections.abc import Mapping

import yaml

from generator.common.errors import InvalidConfigurationError
from generator.common.schema import EnvValue, Port, ProjectPart
from generator.configuration.schema import ConfigFile, NormalizedConfig
from generator.registry.schema import Manifest
from generator.settings.logger import get_logger

logger = get_logger(__name__)


class Normalizer:
    """Uzupełnia konfigurację portami i sekretami z manifestów wybranych packów (6.5)."""

    def __init__(self, config_file: ConfigFile, frontend_manifest: Manifest, backend_manifest: Manifest):
        self.config_file = config_file
        self.manifests = (frontend_manifest, backend_manifest)

    def _get_default_ports(self) -> dict[ProjectPart, Port]:
        """
        Zbiera domyślne porty z manifestów.
        Klucze to części, które są w projekcie.
        """
        default_ports: dict[ProjectPart, Port] = {}
        for manifest in self.manifests:
            default_ports.update(manifest.ports)

        return default_ports

    def _get_required_env_names(self) -> dict[ProjectPart, list[str]]:
        """Zbiera nazwy sekretów wymaganych w każdej części."""
        required_env_names: dict[ProjectPart, list[str]] = {project_part: [] for project_part in self._get_default_ports()}
        for manifest in self.manifests:
            for project_part, env_names in manifest.required_envs.items():
                required_env_names[project_part].extend(env_names)

        return required_env_names

    def _fill_default_ports(self) -> Mapping[ProjectPart, Port]:
        """
        Uzupełnia brakujące porty z manifestów.
        Port nieistniejącej części pomija z ostrzeżeniem.
        """
        default_ports = self._get_default_ports()

        target_ports: dict[ProjectPart, Port] = {}
        for project_part in ProjectPart:
            target_port = self.config_file.ports.get(project_part)

            if project_part not in default_ports:
                if target_port is not None:
                    logger.warning("Ignoring port %s for %s, no selected template pack declares it", target_port, project_part)
                continue

            if target_port is None:
                target_port = default_ports[project_part]

            target_ports[project_part] = target_port

        return target_ports

    def _fill_default_envs(self) -> dict[ProjectPart, dict[str, EnvValue]]:
        """
        Uzupełnia brakujące sekrety.
        Wspólny sekret ma tę samą wartość w każdej części (10.7).
        """
        config_file_envs = self.config_file.envs or {}
        required_env_names = self._get_required_env_names()
        drawn_envs: dict[str, EnvValue] = {}
        target_envs: dict[ProjectPart, dict[str, EnvValue]] = {}

        for project_part, part_envs in config_file_envs.items():
            part_env_names = required_env_names.get(project_part, [])
            for env_name, env_value in part_envs.items():
                if env_name not in part_env_names:
                    logger.warning("Ignoring env %s for %s, no selected template pack requires it", env_name, project_part)
                elif env_name not in drawn_envs:
                    drawn_envs[env_name] = env_value
                elif drawn_envs[env_name] != env_value:
                    raise InvalidConfigurationError(f"Envs with key {env_name} got different values from user")

        for env_names in required_env_names.values():
            for env_name in env_names:
                if env_name not in drawn_envs:
                    drawn_envs[env_name] = EnvValue(secrets.token_urlsafe(32))

        for project_part, env_names in required_env_names.items():
            target_envs[project_part] = {env_name: drawn_envs[env_name] for env_name in env_names}

        return target_envs

    def run_normalization(self) -> NormalizedConfig:
        """Zwraca znormalizowaną konfigurację, a wejściowej nie zmienia."""
        target_ports = self._fill_default_ports()
        target_envs = self._fill_default_envs()

        config_file = self.config_file.model_dump()
        config_file["ports"] = target_ports
        config_file["envs"] = target_envs

        normalized_config = NormalizedConfig.model_validate(config_file)

        logger.debug("Normalized config file: \n%s", yaml.dump(normalized_config.model_dump(mode="json"), sort_keys=False, allow_unicode=True))

        return normalized_config

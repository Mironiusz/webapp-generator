from pathlib import Path

from generator.common.errors import InvalidTemplatePackError
from generator.common.schema import ProjectPart
from generator.registry.loader import Loader
from generator.registry.schema import TYPE_ALLOWED_PORTS, TYPE_REQUIRED_PORTS, Manifest, TemplatePack
from generator.settings.config import COMPOSE_FILE_NAME, TEMPLATE_PACKS_PATH
from generator.settings.logger import get_logger

logger = get_logger(__name__)

MANIFEST_FILE_NAME = "manifest.yaml"
TEMPLATE_PACK_TEMPLATE_NAME = "template"
TEMPLATE_PACK_CONTRIBUTIONS_NAME = "contributions"


class Resolver:
    """Odnajduje template packi w katalogu template_packs i buduje z nich rejestr."""

    def get_pack_dirs(self) -> dict[str, Path]:
        """Zwraca słownik nazwa packa -> katalog packa, pomijając z ostrzeżeniem katalogi bez manifestu."""
        pack_dirs: dict[str, Path] = {}

        for pack_dir in sorted(TEMPLATE_PACKS_PATH.iterdir()):
            if not pack_dir.is_dir():
                continue

            if not (pack_dir / MANIFEST_FILE_NAME).is_file():
                logger.warning("%s is not a valid template pack. %s missing.", pack_dir, MANIFEST_FILE_NAME)
                continue

            pack_dirs[pack_dir.name] = pack_dir

        logger.debug("Detected template packs: %s", ", ".join(pack_dirs))

        return pack_dirs

    def _get_missing_parts(self, template_dir: Path, manifest: Manifest) -> list[ProjectPart]:
        """Zwraca części projektu z manifestu, które nie mają swojego katalogu w katalogu template."""

        return [part for part in manifest.ports if not (template_dir / part).is_dir()]

    def get_template_packs(self) -> dict[str, TemplatePack]:
        """
        Zwraca słownik nazwa packa -> wczytany manifest wraz z nazwą packa i ścieżką do katalogu /template, który jest w packu.
        Pack bez katalogu template, contributions, pliku contributions/docker-compose.yml albo katalogu którejś z części z manifestu, a także pack z niepoprawnym manifestem, przerywa tworzenie rejestru błędem InvalidTemplatePackError.
        """
        template_packs: dict[str, TemplatePack] = {}
        loader = Loader()

        for pack_name, pack_dir in self.get_pack_dirs().items():
            template_dir = pack_dir / TEMPLATE_PACK_TEMPLATE_NAME
            contributions_dir = pack_dir / TEMPLATE_PACK_CONTRIBUTIONS_NAME

            if not template_dir.is_dir():
                raise InvalidTemplatePackError(pack_name, f"Missing /{TEMPLATE_PACK_TEMPLATE_NAME} dir")

            if not contributions_dir.is_dir():
                raise InvalidTemplatePackError(pack_name, f"Missing /{TEMPLATE_PACK_CONTRIBUTIONS_NAME} dir")

            if not (contributions_dir / COMPOSE_FILE_NAME).is_file():
                raise InvalidTemplatePackError(pack_name, f"Missing /{TEMPLATE_PACK_CONTRIBUTIONS_NAME}/{COMPOSE_FILE_NAME}")

            manifest = loader.get_manifest(pack_dir / MANIFEST_FILE_NAME)

            for part in TYPE_REQUIRED_PORTS[manifest.type]:
                if part not in manifest.ports:
                    raise InvalidTemplatePackError(pack_name, f"Manifest does not declare a port for its main part: {part}")

            for key in manifest.ports:
                if key not in TYPE_ALLOWED_PORTS[manifest.type]:
                    allowed_parts = ", ".join(TYPE_ALLOWED_PORTS[manifest.type])
                    raise InvalidTemplatePackError(pack_name, f"Manifest declares a port for part {key}, but a {manifest.type} template pack may declare ports only for: {allowed_parts}")

            for part in manifest.required_envs:
                if part not in manifest.ports:
                    raise InvalidTemplatePackError(pack_name, f"Manifest declares required_envs for part {part} without declaring a port for it")

            missing_parts = self._get_missing_parts(template_dir, manifest)
            if missing_parts:
                raise InvalidTemplatePackError(pack_name, f"Missing dirs for parts in /{TEMPLATE_PACK_TEMPLATE_NAME}: {', '.join(missing_parts)}")

            template_packs[pack_name] = TemplatePack(name=pack_name, path=template_dir, manifest=manifest)

        return template_packs

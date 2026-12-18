from pathlib import Path

from generator.cli.wizard import Wizard
from generator.common.errors import CleanupError, InvalidTemplatePackError, UnknownTemplatePackError
from generator.configuration.loader import Loader as ConfLoader
from generator.configuration.normalization import Normalizer
from generator.configuration.schema import ConfigFile, NormalizedConfig
from generator.configuration.validation import Validator
from generator.output.cleanup import Cleanup
from generator.pipeline.pipeline import Pipeline
from generator.planning.planner import Planner
from generator.planning.schema import GenerationPlan
from generator.registry.resolver import Resolver
from generator.registry.schema import TemplatePack, TemplatePackType
from generator.settings.config import STAGING_DIR
from generator.settings.logger import get_logger

logger = get_logger(__name__)


class Core:
    available_packs: dict[str, TemplatePack]

    def __init__(self, config_path: Path | None, force: bool) -> None:
        """
        Tworzy Core.
        """
        self.config_path = config_path
        self.force = force
        logger.info("Core created")

    def _load_available_packs(self) -> dict[str, TemplatePack]:
        """
        Wczytuje manifesty dostępnych template packów.
        Zwraca słownik nazwa packa -> wczytany manifest.
        """

        resolver = Resolver()
        template_packs = resolver.get_template_packs()
        logger.info("Available template packs loaded")
        return template_packs

    def _get_config(self) -> ConfigFile:
        """
        Zwraca konfigurację z pliku podanego w argumentach, a bez pliku z kreatora, który zbiera też zgodę na zastąpienie katalogu projektu.
        Sprawdza też, czy wskazane w niej template packi istnieją i mają właściwy typ (6.4).
        """

        if self.config_path is None:
            answers = Wizard(self.available_packs, self.force).get_answers()
            config_file = answers.config_file
            self.force = answers.force
        else:
            config_file = ConfLoader(self.config_path).get_config()
            logger.info("Config file loaded")

        if config_file.backend not in self.available_packs:
            raise UnknownTemplatePackError(config_file.backend)

        backend_manifest = self.available_packs[config_file.backend].manifest
        if backend_manifest.type is not TemplatePackType.BACKEND_DB:
            raise InvalidTemplatePackError(config_file.backend, "Template pack is not a backend template pack")

        if config_file.frontend not in self.available_packs:
            raise UnknownTemplatePackError(config_file.frontend)

        frontend_manifest = self.available_packs[config_file.frontend].manifest
        if frontend_manifest.type is not TemplatePackType.FRONTEND:
            raise InvalidTemplatePackError(config_file.frontend, "Template pack is not a frontend template pack")

        logger.info("Target packs verified")

        return config_file

    def _normalize_config(self, config_file: ConfigFile) -> NormalizedConfig:
        """Spełnia 6.5"""
        frontend_manifest = self.available_packs[config_file.frontend].manifest
        backend_manifest = self.available_packs[config_file.backend].manifest

        normalizer = Normalizer(config_file, frontend_manifest, backend_manifest)
        normalized_config = normalizer.run_normalization()

        logger.info("Config normalized")

        return normalized_config

    def _validate_config(self, config: NormalizedConfig) -> NormalizedConfig:
        """Spełnia 6.6"""
        validator = Validator(config, self.force)
        validator.run_validation()

        logger.info("Config validated")

        return config

    def _create_generation_plan(self, config: NormalizedConfig) -> GenerationPlan:
        """Tworzy plan generacji"""
        planner = Planner(config, self.available_packs)
        generation_plan = planner.create_generation_plan()
        logger.info("Generation plan created")

        return generation_plan

    def _run_cleanup_after_failure(self) -> str | None:
        """
        Uruchamia cleanup po błędzie albo przerwaniu kroku i zwraca opis jego niepowodzenia albo None, jeśli cleanup się udał.
        Nie przepuszcza żadnego wyjątku, bo niepowodzenie cleanupu nie może przykryć pierwotnego błędu (6.10), a przerwanie kończy cleanup bez blokowania (8.4).
        """
        try:
            Cleanup(STAGING_DIR).run_cleanup()
        except KeyboardInterrupt:
            return "Cleanup interrupted"
        except CleanupError as e:
            return str(e)
        except Exception as e:
            return f"Cleanup failed with an internal error: {e}"
        return None

    def _run_pipeline(self, generation_plan: GenerationPlan) -> None:
        """
        Wykonuje po kolei kroki pipeline'u.
        Po błędzie albo przerwaniu kroku uruchamia cleanup całego runa i przepuszcza pierwotny wyjątek, a nieudany cleanup dopisuje do niego jako notatkę.
        Wyjątkiem jest krok 14, bo po kroku 13 projekt jest już w katalogu projektu, więc generacja jest udana mimo błędu.
        """
        pipeline = Pipeline(generation_plan)
        try:
            for _step in pipeline:
                pass
        except BaseException as error:
            cleanup_failure = self._run_cleanup_after_failure()
            if not pipeline.project_dir_ready:
                if cleanup_failure is not None:
                    error.add_note(cleanup_failure)
                raise
            if cleanup_failure is not None:
                logger.warning(
                    "Project generated, but staging directory %s was not removed (%s; %s). The next run will remove it, or you can delete it manually.",
                    STAGING_DIR,
                    error,
                    cleanup_failure,
                )
            else:
                logger.info("Removing staging failed (%s), but cleanup removed the staging directory", error)

        logger.info("Pipeline ran")

    def _show_stats(self) -> None:
        logger.info("[mock] Stats shown")

    def run_generator(self) -> None:
        self.available_packs = self._load_available_packs()
        config = self._get_config()
        config = self._normalize_config(config)
        config = self._validate_config(config)
        generation_plan = self._create_generation_plan(config)
        self._run_pipeline(generation_plan)
        self._show_stats()

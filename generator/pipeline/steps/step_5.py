from generator.common.compose import build_images
from generator.settings.config import STAGING_DIR
from generator.settings.logger import get_logger

logger = get_logger(__name__)


class Step5:
    """Krok 5: budowanie obrazów przez Docker Compose."""

    def build_images(self) -> None:
        """Buduje obrazy projektu, bez testowych."""
        build_images(STAGING_DIR)
        logger.info("Built images for project")

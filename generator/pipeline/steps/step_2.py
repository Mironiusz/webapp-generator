import shutil
from collections.abc import Mapping

from generator.common.errors import GeneratorError
from generator.common.schema import ProjectPart
from generator.planning.schema import SourceFiles
from generator.settings.config import STAGING_DIR
from generator.settings.logger import get_logger

logger = get_logger(__name__)


class Step2:
    """Zarządza wykonaniem kroku 2: skopiowanie wszystkich plików całościowych z template packów do stagingu."""

    def __init__(self, full_files: Mapping[ProjectPart, SourceFiles]):
        self.full_files = full_files

    def copy_full_files(self) -> None:
        """Kopiuje wszystkie pliki całościowe z template packów do stagingu."""
        for part_files in self.full_files.values():
            for full_file in part_files.files:
                src_file = part_files.source_dir / full_file
                dst_file = STAGING_DIR / full_file
                try:
                    dst_file.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(src_file, dst_file)
                except OSError as e:
                    raise GeneratorError(f"Could not copy {src_file} to {dst_file}: {e}") from e

        logger.info("Rendered full files from template packs")

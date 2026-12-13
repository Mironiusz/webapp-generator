import sys

import pytest

from generator.common.errors import GeneratorError
from generator.pipeline.steps.step_14 import Step14


def test_remove_staging_removes_staging_dir(finalized_staging_dir):
    """Sprawdza, czy krok 14 usuwa katalog stagingu razem z projektem i plikiem z metadanymi runa, bo po udanym runie staging nie zostaje na dysku (arch 7.2, 9.1)."""
    Step14().remove_staging()

    assert not finalized_staging_dir.exists()


@pytest.mark.skipif(sys.platform != "win32", reason="Only Windows blocks removing a file opened by another program")
def test_remove_staging_raises_generator_error_with_staging_path_when_file_in_staging_is_open(finalized_staging_dir):
    """
    Sprawdza, czy plik w stagingu otwarty przez inny program, np. proces, który został po weryfikacji, albo antywirus, kończy krok 14 błędem GeneratorError ze ścieżką stagingu, a nie surowym błędem systemu plików (arch 6.10, 7.4).
    Błąd w kroku 14 nie oznacza nieudanej generacji (arch 6.9), ale krok zgłasza go tak samo jak każdy inny krok.
    """
    with (finalized_staging_dir / "backend/app/main.py").open("rb"), pytest.raises(GeneratorError) as pr:
        Step14().remove_staging()

    assert str(finalized_staging_dir) in str(pr.value)

import pytest

from generator.pipeline.steps.step_1 import Step1

LEFTOVER_FILES = ["backend/app/main.py", "backend/.env", "frontend/nuxt.config.ts"]


@pytest.mark.parametrize("leftover_files", [pytest.param([], id="first_run"), pytest.param(LEFTOVER_FILES, id="after_killed_run")])
def test_prepare_staging_leaves_empty_staging_dir(tmp_path, monkeypatch, leftover_files):
    """
    Sprawdza, czy po kroku 1 staging istnieje i jest pusty niezależnie od tego, co zostało po poprzednim runie, bo każdy run zaczyna od pustego stagingu (arch 7.2, 8.4, 9.1, KA-IDEMP-01).
    Parametryzacja: pierwszy run bez stagingu, staging z plikami projektu po runie zabitym w kroku 2 albo 3.
    STAGING_DIR jest podmieniony, żeby test nie usunął prawdziwego stagingu w TEMP.
    """
    staging_dir = tmp_path / "staging"
    monkeypatch.setattr("generator.pipeline.steps.step_1.STAGING_DIR", staging_dir)
    for relative_path in leftover_files:
        file_path = staging_dir / relative_path
        file_path.parent.mkdir(parents=True, exist_ok=True)
        file_path.write_text(relative_path, encoding="utf-8")

    Step1().prepare_staging()

    assert staging_dir.is_dir()
    assert list(staging_dir.iterdir()) == []

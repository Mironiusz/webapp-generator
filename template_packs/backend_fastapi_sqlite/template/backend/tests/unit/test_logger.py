import pytest

from app.core.logger import get_logger


@pytest.mark.parametrize(
    ("name", "expected"),
    [
        ("app.main", "backend.app.main"),
        ("  app.db  ", "backend.app.db"),
        ("__main__", "backend"),
        ("backend", "backend"),
        ("backend.users", "backend.users"),
    ],
)
def test_get_logger_places_logger_in_application_namespace(name: str, expected: str) -> None:
    """Sprawdza, że każdy logger modułu trafia pod bazowy logger aplikacji i nie dubluje jego nazwy."""
    assert get_logger(name).name == expected


def test_get_logger_rejects_blank_name() -> None:
    """Sprawdza, że pusta nazwa loggera jest odrzucana zamiast podpiąć się pod root logger."""
    with pytest.raises(ValueError, match="nie może być pusta"):
        get_logger("   ")

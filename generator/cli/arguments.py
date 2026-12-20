import argparse
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Args:
    """
    Model argumentów.
    Brak config_path oznacza tryb kreatora.
    """

    config_path: Path | None
    force: bool


def parse_arguments(args: list[str]) -> Args:
    """Parsuje podane argumenty i zwraca obiekt."""
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("config_path", nargs="?", type=Path, help="path to the configuration file, leave it out to use the wizard")
    parser.add_argument("--force", action="store_true", help="replace a non-empty project directory")

    arguments = parser.parse_args(args)
    return Args(arguments.config_path, arguments.force)

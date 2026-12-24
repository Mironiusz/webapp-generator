"""Komendy Django dla backendu, np. migracje i serwer developerski."""

import os
import sys

from django.core.management import execute_from_command_line


def main() -> None:
    """Uruchamia komendę podaną w wierszu poleceń."""
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
    execute_from_command_line(sys.argv)


if __name__ == "__main__":
    main()

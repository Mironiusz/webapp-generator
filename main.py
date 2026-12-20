import sys
from typing import NoReturn

from generator.cli.arguments import parse_arguments
from generator.common.errors import GeneratorError
from generator.core import Core
from generator.settings.logger import configure_logging, get_logger

logger = get_logger(__name__)


def exit_with_error(message: str, error: BaseException, exit_code: int, with_stack_trace: bool = False) -> NoReturn:
    """Pokazuje błąd z notatkami i kończy generator podanym kodem."""
    logger.error(message)
    if with_stack_trace:
        logger.debug("Stack trace of the internal error", exc_info=error)
    notes: list[str] = getattr(error, "__notes__", [])
    for note in notes:
        logger.error(note)
    raise SystemExit(exit_code) from error


def main() -> None:
    """Uruchamia generator z argumentami z konsoli i zamienia błędy na kody wyjścia."""
    arguments = parse_arguments(sys.argv[1:])
    configure_logging()

    core = Core(arguments.config_path, arguments.force)

    try:
        core.run_generator()
    except GeneratorError as e:
        exit_with_error(str(e), e, 1)
    except KeyboardInterrupt as e:
        exit_with_error("Generator interrupted", e, 130)
    except Exception as e:
        exit_with_error(f"Internal error: {e}", e, 1, with_stack_trace=True)


if __name__ == "__main__":
    main()

import sys
from typing import NoReturn

from generator.cli.arguments import parse_arguments
from generator.common.errors import GeneratorError
from generator.core import Core
from generator.settings.logger import configure_logging, get_logger

logger = get_logger(__name__)


def exit_with_error(message: str, error: BaseException, exit_code: int, with_stack_trace: bool = False) -> NoReturn:
    """
    Pokazuje komunikat o błędzie, a po nim notatki dopisane do wyjątku i kończy generator podanym kodem wyjścia.
    Trace stosu dołącza tylko z flagą, bo potrzebny jest wyłącznie przy błędzie w kodzie generatora (6.10).
    """
    logger.error(message, exc_info=error if with_stack_trace else None)
    notes: list[str] = getattr(error, "__notes__", [])
    for note in notes:
        logger.error(note)
    raise SystemExit(exit_code) from error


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

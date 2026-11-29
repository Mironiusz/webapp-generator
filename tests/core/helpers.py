from functools import partial

import pytest

from generator.common.errors import CleanupError
from generator.core.core import Core

LAST_STEP = 14

PROJECT_DIR_STEP = 13

PROJECT_TESTS_STEP = 9

LOCKED_STAGING_REASON = "Could not remove staging directory: the file is being used by another process"

CLEANUP_FAILURES = [
    pytest.param(partial(CleanupError, LOCKED_STAGING_REASON), id="cleanup_error"),
    pytest.param(partial(RuntimeError, "Unexpected error in cleanup"), id="cleanup_internal_error"),
    pytest.param(KeyboardInterrupt, id="cleanup_interruption"),
]


def catch_run_generator() -> BaseException | None:
    """
    Uruchamia run_generator na nowym Core i zwraca wyjątek, który z niego wyszedł, albo None po udanej generacji.
    Łapie też KeyboardInterrupt, bo wypuszczony z testu przerwałby całą sesję pytesta, zamiast oblać jeden test.
    """
    try:
        Core().run_generator()
    except (Exception, KeyboardInterrupt) as e:
        return e
    return None

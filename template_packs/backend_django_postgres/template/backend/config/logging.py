import logging
from collections.abc import Iterator
from types import TracebackType
from typing import override

import django.db
import psycopg

type ExceptionInfo = tuple[type[BaseException], BaseException, TracebackType | None] | tuple[None, None, None]


class DatabaseSafeFormatter(logging.Formatter):
    """
    Skraca w śladzie wyjątku błędy bazy do pierwszej linii, czyli do głównego komunikatu.
    W dalszych liniach PostgreSQL podaje wartości pól, np. email i hash hasła.
    """

    @override
    def formatException(self, ei: ExceptionInfo) -> str:
        """Zwraca ślad wyjątku z pierwotną przyczyną, bez wartości z bazy."""
        text = super().formatException(ei)
        for error in _iterate_error_chain(ei[1]):
            if isinstance(error, (django.db.Error, psycopg.Error)):
                message = str(error)
                text = text.replace(message, message.partition("\n")[0])
        return text


def _iterate_error_chain(error: BaseException | None) -> Iterator[BaseException]:
    """Zwraca wyjątek i wszystkie jego przyczyny."""
    while error is not None:
        yield error
        error = error.__cause__ or error.__context__

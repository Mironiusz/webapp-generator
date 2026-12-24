import logging
import sys

import django.db
import psycopg

from config.logging import DatabaseSafeFormatter

MAIN_MESSAGE = 'duplicate key value violates unique constraint "users_user_username_key"'


def _create_database_message(username: str) -> str:
    """Zwraca komunikat, w którym PostgreSQL podał nazwę użytkownika."""
    return f"{MAIN_MESSAGE}\nDETAIL:  Key (username)=({username}) already exists."


def _format_failed_save(username: str) -> str:
    """Zwraca wpis w logu po błędzie zapisu użytkownika o podanej nazwie."""
    message = _create_database_message(username)
    try:
        try:
            raise psycopg.errors.UniqueViolation(message)
        except psycopg.Error as error:
            raise django.db.IntegrityError(message) from error
    except django.db.IntegrityError:
        record = logging.LogRecord("users", logging.ERROR, __file__, 1, "Zapis się nie udał", None, sys.exc_info())
    return DatabaseSafeFormatter().format(record)


def test_removes_row_values_from_database_error() -> None:
    """Ślad błędu bazy ma komunikat główny i przyczynę, ale nie ma wartości pola."""
    entry = _format_failed_save("janina-testowa")
    assert "janina-testowa" not in entry
    assert "DETAIL" not in entry
    assert f"psycopg.errors.UniqueViolation: {MAIN_MESSAGE}" in entry
    assert f"django.db.utils.IntegrityError: {MAIN_MESSAGE}" in entry


def test_removes_value_with_new_line() -> None:
    """Wartość z nową linią znika w całości, a nie tylko do końca linii."""
    entry = _format_failed_save("janina\ntestowa")
    assert "janina" not in entry
    assert "testowa" not in entry


def test_removes_row_values_from_cause_of_other_error() -> None:
    """Wartości pola znikają także wtedy, gdy błąd bazy jest tylko przyczyną innego błędu."""
    database_error = django.db.IntegrityError(_create_database_message("janina-testowa"))
    try:
        raise RuntimeError("Zapis się nie udał") from database_error
    except RuntimeError:
        record = logging.LogRecord("users", logging.ERROR, __file__, 1, "Błąd", None, sys.exc_info())
    entry = DatabaseSafeFormatter().format(record)
    assert "janina-testowa" not in entry
    assert MAIN_MESSAGE in entry


def test_keeps_message_of_other_errors() -> None:
    """Błąd spoza bazy zostaje w logu bez zmian, także wieloliniowy."""
    try:
        raise RuntimeError("pierwsza linia\ndruga linia")
    except RuntimeError:
        record = logging.LogRecord("users", logging.ERROR, __file__, 1, "Błąd", None, sys.exc_info())
    assert "RuntimeError: pierwsza linia\ndruga linia" in DatabaseSafeFormatter().format(record)

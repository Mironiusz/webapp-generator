from __future__ import annotations

from collections.abc import Mapping
from typing import ClassVar

from fastapi import status


class AppError(Exception):
    """Bazowa klasa błędu aplikacji z kodem HTTP i komunikatem `detail` zapisanymi w klasie."""

    status_code: ClassVar[int]
    detail: ClassVar[str]
    headers: ClassVar[Mapping[str, str] | None] = None

    def __init__(self) -> None:
        """Ustawia `detail` z klasy jako komunikat wyjątku, widoczny w logach i tracebackach."""
        super().__init__(self.detail)


class BadRequestError(AppError):
    """Bazowa klasa błędu typu `400 Bad Request`."""

    status_code = status.HTTP_400_BAD_REQUEST


class UnauthorizedError(AppError):
    """Bazowa klasa błędu typu `401 Unauthorized`."""

    status_code = status.HTTP_401_UNAUTHORIZED
    headers: ClassVar[Mapping[str, str] | None] = {"WWW-Authenticate": "Bearer"}


class ForbiddenError(AppError):
    """Bazowa klasa błędu typu `403 Forbidden`."""

    status_code = status.HTTP_403_FORBIDDEN


class NotFoundError(AppError):
    """Bazowa klasa błędu typu `404 Not Found`."""

    status_code = status.HTTP_404_NOT_FOUND


class ConflictError(AppError):
    """Bazowa klasa błędu typu `409 Conflict`."""

    status_code = status.HTTP_409_CONFLICT

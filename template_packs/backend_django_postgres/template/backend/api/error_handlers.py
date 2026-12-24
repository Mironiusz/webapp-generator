import logging
from http import HTTPStatus
from typing import Any

from django.http import HttpRequest, JsonResponse
from rest_framework.exceptions import APIException, AuthenticationFailed, MethodNotAllowed, NotAuthenticated, ParseError, UnsupportedMediaType, ValidationError
from rest_framework.response import Response
from rest_framework.views import APIView, exception_handler

from api.exceptions import ApplicationError

logger = logging.getLogger(__name__)

AUTHENTICATION_ERRORS = (NotAuthenticated, AuthenticationFailed)
INVALID_DATA_ERRORS = (ValidationError, ParseError, UnsupportedMediaType)

INVALID_DATA_DETAIL = "Invalid request data"


def handle_api_error(error: Exception, context: dict[str, Any]) -> Response | None:
    """
    Zamienia błąd widoku na odpowiedź z kontraktu.
    Dla nieobsłużonego wyjątku zwraca None, więc trafia on do logu i do handle_server_error.
    """
    request, view = context["request"], context["view"]
    if not _has_method(view, request.method):
        error = MethodNotAllowed(request.method)

    response = exception_handler(error, context)
    if response is None:
        return None

    if isinstance(error, INVALID_DATA_ERRORS):
        logger.info("Request %s %s odrzucony przez walidację, pola: %s", request.method, request.path, _get_invalid_fields(error))
        response.status_code = HTTPStatus.BAD_REQUEST

    response.data = {"detail": _get_detail(error, response.status_code)}
    if response.status_code == HTTPStatus.UNAUTHORIZED:
        response["WWW-Authenticate"] = "Bearer"
    return response


def handle_bad_request(request: HttpRequest, exception: Exception) -> JsonResponse:
    """Odpowiada na request, który Django odrzuca przed widokiem, np. z hostem spoza ALLOWED_HOSTS."""
    return JsonResponse({"detail": INVALID_DATA_DETAIL}, status=HTTPStatus.BAD_REQUEST)


def handle_not_found(request: HttpRequest, exception: Exception) -> JsonResponse:
    """Odpowiada na request z adresem, którego nie ma na liście."""
    return JsonResponse({"detail": HTTPStatus.NOT_FOUND.phrase}, status=HTTPStatus.NOT_FOUND)


def handle_server_error(request: HttpRequest) -> JsonResponse:
    """Odpowiada na nieobsłużony wyjątek. Jego ślad zapisuje w logu Django."""
    return JsonResponse({"detail": "Internal server error"}, status=HTTPStatus.INTERNAL_SERVER_ERROR)


def _has_method(view: APIView, method: str) -> bool:
    """
    Sprawdza, czy widok obsługuje metodę requestu.
    DRF dolicza OPTIONS do każdego widoku, a w tym projekcie jest ona wyłączona.
    """
    return method != "OPTIONS" and method in view.allowed_methods


def _get_detail(error: Exception, status_code: int) -> str:
    """Zwraca treść błędu, a gdy kontrakt jej nie podaje, standardową nazwę statusu."""
    if isinstance(error, ApplicationError):
        return str(error.detail)
    if isinstance(error, INVALID_DATA_ERRORS):
        return INVALID_DATA_DETAIL
    if isinstance(error, AUTHENTICATION_ERRORS):
        return "Not authenticated"
    return HTTPStatus(status_code).phrase


def _get_invalid_fields(error: APIException) -> str:
    """Zwraca nazwy pól, które nie przeszły walidacji, albo brak, gdy błąd dotyczy całego body."""
    return ", ".join(map(str, error.detail)) if isinstance(error.detail, dict) else "brak"

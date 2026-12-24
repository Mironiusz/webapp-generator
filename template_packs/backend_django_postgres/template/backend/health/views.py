from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from health.services import is_database_up, is_schema_ready


class HealthView(APIView):
    """Informuje, czy backend odpowiada, bez sprawdzania bazy."""

    authentication_classes = ()
    permission_classes = (AllowAny,)

    def get(self, _request: Request) -> Response:
        """Zwraca stały stan ok."""
        return Response({"status": "ok"})


class DatabaseHealthView(APIView):
    """Informuje, czy backend łączy się z bazą."""

    authentication_classes = ()
    permission_classes = (AllowAny,)

    def get(self, _request: Request) -> Response:
        """Zwraca 200 przy działającej bazie, a 503 bez niej."""
        if not is_database_up():
            return Response({"status": "degraded", "database_status": "down"}, status=status.HTTP_503_SERVICE_UNAVAILABLE)
        return Response({"status": "ok", "database_status": "up"})


class ReadinessView(APIView):
    """Informuje, czy backend może obsługiwać ruch."""

    authentication_classes = ()
    permission_classes = (AllowAny,)

    def get(self, _request: Request) -> Response:
        """Zwraca 200, gdy baza działa i ma wszystkie migracje, a w pozostałych przypadkach 503."""
        if not is_database_up():
            return Response({"status": "degraded", "database_status": "down", "schema_status": "unknown"}, status=status.HTTP_503_SERVICE_UNAVAILABLE)
        if not is_schema_ready():
            return Response({"status": "degraded", "database_status": "up", "schema_status": "not_migrated"}, status=status.HTTP_503_SERVICE_UNAVAILABLE)
        return Response({"status": "ok", "database_status": "up", "schema_status": "ready"})

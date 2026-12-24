import json

from django.http import HttpResponse


def assert_error(response: HttpResponse, status_code: int, detail: str) -> None:
    """Sprawdza status, całe body błędu i nagłówek, który kontrakt wymaga przy 401 (KA-API-14)."""
    assert response.status_code == status_code
    assert response.headers["Content-Type"] == "application/json"
    assert json.loads(response.content) == {"detail": detail}
    assert response.headers.get("WWW-Authenticate") == ("Bearer" if status_code == 401 else None)

"""Główna lista adresów i handlery błędów spoza widoków."""

from django.urls import include, path

urlpatterns = [
    path("", include("health.urls")),
    path("api/v1/", include("api.urls")),
]

handler400 = "api.error_handlers.handle_bad_request"
handler404 = "api.error_handlers.handle_not_found"
handler500 = "api.error_handlers.handle_server_error"

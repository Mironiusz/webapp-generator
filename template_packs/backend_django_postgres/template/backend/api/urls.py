"""Adresy aplikacji wystawione pod /api/v1/."""

from django.urls import include, path

urlpatterns = [
    path("auth/", include("users.urls")),
]

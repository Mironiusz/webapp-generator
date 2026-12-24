"""Adresy endpointów health."""

from django.urls import path

from health.views import DatabaseHealthView, HealthView, ReadinessView

urlpatterns = [
    path("health", HealthView.as_view()),
    path("health/db", DatabaseHealthView.as_view()),
    path("health/ready", ReadinessView.as_view()),
]

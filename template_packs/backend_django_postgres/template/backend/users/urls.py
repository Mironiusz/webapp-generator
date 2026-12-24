"""Adresy rejestracji, logowania i danych użytkownika."""

from django.urls import path

from users.views import CurrentUserView, LoginView, RegisterView

urlpatterns = [
    path("register", RegisterView.as_view()),
    path("login", LoginView.as_view()),
    path("me", CurrentUserView.as_view()),
]

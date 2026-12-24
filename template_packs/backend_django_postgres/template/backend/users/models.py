from typing import override

from django.contrib.auth.models import AbstractBaseUser, BaseUserManager
from django.db import models


class UserManager(BaseUserManager["User"]):
    """Zapisuje użytkowników z adresem email pisanym małymi literami."""

    @override
    @classmethod
    def normalize_email(cls, email: str | None) -> str:
        """Zamienia cały adres na małe litery, bo Django robi to tylko z domeną."""
        return (email or "").lower()

    def create_user(self, email: str, password: str, username: str | None = None) -> "User":
        """Zapisuje użytkownika z hashem hasła."""
        user = self.model(email=self.normalize_email(email), username=username)
        user.set_password(password)
        user.save(using=self._db)
        return user


class User(AbstractBaseUser):
    """Użytkownik, który loguje się adresem email."""

    last_login = None

    email = models.EmailField(max_length=254, unique=True)
    username = models.CharField(max_length=64, unique=True, null=True, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    objects = UserManager()

    USERNAME_FIELD = "email"

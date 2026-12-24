from typing import override

from rest_framework import serializers

from api.fields import StrictCharField, StrictEmailField
from users.models import User


class NormalizedEmailField(StrictEmailField):
    """Adres email w postaci, w jakiej trafia do bazy."""

    @override
    def to_internal_value(self, data: object) -> str:
        """Zamienia adres na małe litery przed sprawdzeniem długości, bo niektóre znaki stają się wtedy dłuższe."""
        return User.objects.normalize_email(super().to_internal_value(data))


class LoginSerializer(serializers.Serializer[User]):
    """Dane logowania."""

    email = NormalizedEmailField(max_length=254)
    password = StrictCharField(min_length=8, max_length=128)


class RegisterSerializer(LoginSerializer):
    """Dane rejestracji. Pominięty username ma wartość None."""

    username = StrictCharField(min_length=3, max_length=64, allow_null=True, default=None)


class UserSerializer(serializers.ModelSerializer[User]):
    """Użytkownik w kształcie z kontraktu API."""

    class Meta:
        """Jawna lista pól, żeby nowa kolumna modelu nie trafiła sama do odpowiedzi."""

        model = User
        fields = ("id", "username", "email", "is_active")


class AccessTokenSerializer(serializers.Serializer[dict[str, str]]):
    """Odpowiedź na udane logowanie."""

    access_token = serializers.CharField()
    token_type = serializers.CharField(default="bearer")

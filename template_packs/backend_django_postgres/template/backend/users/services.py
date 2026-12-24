from django.contrib.auth import authenticate
from django.db import IntegrityError, transaction
from psycopg.errors import UniqueViolation

from users.exceptions import InactiveUserError, InvalidCredentialsError, UserAlreadyExistsError
from users.models import User


def register_user(email: str, password: str, username: str | None) -> User:
    """
    Tworzy konto użytkownika.
    Zajęty email albo nazwę użytkownika wykrywa baza, bo sprawdzenie przed zapisem przepuściłoby dwie rejestracje na raz.
    """
    try:
        with transaction.atomic():
            return User.objects.create_user(email=email, password=password, username=username)
    except IntegrityError as error:
        if isinstance(error.__cause__, UniqueViolation):
            raise UserAlreadyExistsError from error
        raise


def authenticate_user(email: str, password: str) -> User:
    """Zwraca aktywnego użytkownika o podanym adresie email i haśle."""
    user = authenticate(username=email, password=password)
    if user is None:
        raise InvalidCredentialsError
    ensure_user_is_active(user)
    return user


def ensure_user_is_active(user: User) -> None:
    """Rzuca InactiveUserError, gdy konto jest wyłączone."""
    if not user.is_active:
        raise InactiveUserError

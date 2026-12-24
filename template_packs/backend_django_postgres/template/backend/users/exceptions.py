from rest_framework import status

from api.exceptions import ApplicationError


class UserAlreadyExistsError(ApplicationError):
    """Email albo nazwa użytkownika są już zajęte."""

    status_code = status.HTTP_409_CONFLICT
    default_detail = "User already exists"


class InvalidCredentialsError(ApplicationError):
    """Nie ma konta o podanym adresie email albo hasło jest złe."""

    status_code = status.HTTP_401_UNAUTHORIZED
    default_detail = "Invalid credentials"


class InactiveUserError(ApplicationError):
    """Konto użytkownika jest wyłączone."""

    status_code = status.HTTP_403_FORBIDDEN
    default_detail = "Inactive user"

import pytest
from django.core.management import call_command
from django.db import IntegrityError, connection

from tests.conftest import EMAIL, PASSWORD, USERNAME
from users.models import User

pytestmark = pytest.mark.django_db

USER_TABLE = "users_user"


def test_migrations_create_user_table() -> None:
    """KA-DATA-01 i KA-DATA-02: migracje pustej bazy tworzą tabelę użytkownika, w której tylko username może być puste."""
    with connection.cursor() as cursor:
        columns = {column.name: column.null_ok for column in connection.introspection.get_table_description(cursor, USER_TABLE)}
    assert columns == {"id": False, "password": False, "email": False, "username": True, "is_active": False, "created_at": False, "updated_at": False}


def test_models_match_migrations() -> None:
    """Modele nie rozjechały się z migracjami. Przy różnicy komenda kończy się wyjątkiem SystemExit."""
    call_command("makemigrations", check=True, dry_run=True, verbosity=0)


def test_migrations_can_be_reverted_and_applied_again() -> None:
    """Migracje aplikacji users da się cofnąć do zera i wykonać ponownie."""
    call_command("migrate", "users", "zero", verbosity=0)
    assert USER_TABLE not in connection.introspection.table_names()

    call_command("migrate", verbosity=0)
    assert USER_TABLE in connection.introspection.table_names()


@pytest.mark.parametrize(("email", "username"), [(EMAIL, "inna-nazwa"), ("inny@example.com", USERNAME)], ids=["same_email", "same_username"])
def test_database_rejects_duplicate(user: User, email: str, username: str) -> None:
    """KA-DATA-02: unikalności emaila i nazwy użytkownika pilnuje baza."""
    with pytest.raises(IntegrityError):
        User.objects.create_user(email=email, password=PASSWORD, username=username)

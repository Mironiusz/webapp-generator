import pytest
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.users import service
from app.modules.users.exceptions import InactiveUserError, InvalidCredentialsError, UserAlreadyExistsError
from app.modules.users.models import User
from app.modules.users.schemas import UserCreate, UserLogin

EMAIL = "jan@example.com"
PASSWORD = "Haslo-testowe-123"


async def _create_user(session: AsyncSession, email: str = EMAIL, username: str | None = None) -> User:
    """Rejestruje użytkownika przez service z poprawnym hasłem testowym."""
    return await service.create_user(session, UserCreate(email=email, password=PASSWORD, username=username))


async def test_create_user_persists_user_with_password_hash(db_session: AsyncSession) -> None:
    """KA-TEST-03 i KA-DATA-03: service zapisuje użytkownika w bazie, a hasło tylko jako hash."""
    user = await _create_user(db_session, email="Jan@Example.com", username="jan")

    row = (await db_session.execute(text("SELECT username, email, pass_hash, is_active FROM users WHERE id = :id"), {"id": user.id})).one()
    assert row.username == "jan"
    assert row.email == EMAIL
    assert row.pass_hash != PASSWORD
    assert row.pass_hash.startswith("$argon2")
    assert row.is_active == 1


async def test_create_user_rejects_duplicate_email(db_session: AsyncSession) -> None:
    """Sprawdza, że unikalny indeks na email w bazie kończy się błędem UserAlreadyExistsError."""
    await _create_user(db_session)
    with pytest.raises(UserAlreadyExistsError):
        await _create_user(db_session, username="inny")


async def test_create_user_rejects_duplicate_username(db_session: AsyncSession) -> None:
    """Sprawdza, że unikalny indeks na username w bazie kończy się błędem UserAlreadyExistsError."""
    await _create_user(db_session, username="jan")
    with pytest.raises(UserAlreadyExistsError):
        await _create_user(db_session, email="inny@example.com", username="jan")


async def test_authenticate_user_returns_user_for_valid_credentials(db_session: AsyncSession) -> None:
    """Sprawdza, że poprawny email i hasło zwracają zapisanego użytkownika."""
    created = await _create_user(db_session)
    user = await service.authenticate_user(db_session, UserLogin(email=EMAIL, password=PASSWORD))
    assert user.id == created.id


@pytest.mark.parametrize(("email", "password"), [(EMAIL, "Zle-haslo-123"), ("nikt@example.com", PASSWORD)], ids=["zle haslo", "brak konta"])
async def test_authenticate_user_rejects_invalid_credentials(db_session: AsyncSession, email: str, password: str) -> None:
    """Sprawdza, że złe hasło i nieistniejący email kończą się tym samym błędem InvalidCredentialsError."""
    await _create_user(db_session)
    with pytest.raises(InvalidCredentialsError):
        await service.authenticate_user(db_session, UserLogin(email=email, password=password))


async def test_authenticate_user_verifies_password_also_for_unknown_email(db_session: AsyncSession, verified_password_hashes: list[str]) -> None:
    """Sprawdza, że dla nieistniejącego emaila też liczona jest weryfikacja Argon2, więc czas odpowiedzi nie zdradza, czy konto istnieje."""
    with pytest.raises(InvalidCredentialsError):
        await service.authenticate_user(db_session, UserLogin(email="nikt@example.com", password=PASSWORD))
    assert len(verified_password_hashes) == 1
    assert verified_password_hashes[0].startswith("$argon2")


async def test_authenticate_user_rejects_inactive_user(db_session: AsyncSession) -> None:
    """Sprawdza, że dezaktywowany użytkownik z poprawnym hasłem dostaje InactiveUserError."""
    user = await _create_user(db_session)
    user.is_active = False
    await db_session.commit()

    with pytest.raises(InactiveUserError):
        await service.authenticate_user(db_session, UserLogin(email=EMAIL, password=PASSWORD))


async def test_get_user_by_id_returns_user_or_none(db_session: AsyncSession) -> None:
    """Sprawdza, że użytkownik jest pobierany po id, a dla nieistniejącego id wynik to None."""
    created = await _create_user(db_session)

    found = await service.get_user_by_id(db_session, created.id)
    assert found is not None
    assert found.email == EMAIL
    assert await service.get_user_by_id(db_session, created.id + 1) is None


async def test_engine_enables_foreign_keys(db_session: AsyncSession) -> None:
    """Sprawdza, że silnik z build_engine włącza egzekwowanie kluczy obcych w połączeniu SQLite."""
    assert await db_session.scalar(text("PRAGMA foreign_keys")) == 1

from typing import Annotated, Literal

from pydantic import AfterValidator, BaseModel, ConfigDict, EmailStr, Field

EmailAddress = Annotated[EmailStr, Field(max_length=254), AfterValidator(str.lower)]
Password = Annotated[str, Field(min_length=8, max_length=128)]


class UserRead(BaseModel):
    """Dane użytkownika zwracane przez API, bez hasha hasła."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    username: str | None
    email: str
    is_active: bool


class UserCreate(BaseModel):
    """Dane rejestracji: email, hasło i opcjonalna nazwa użytkownika."""

    username: Annotated[str | None, Field(min_length=3, max_length=64)] = None
    email: EmailAddress
    password: Password


class UserLogin(BaseModel):
    """Dane logowania emailem i hasłem."""

    email: EmailAddress
    password: Password


class UserTokenResponse(BaseModel):
    """Odpowiedź logowania z tokenem dostępowym typu bearer."""

    access_token: str
    token_type: Literal["bearer"] = "bearer"

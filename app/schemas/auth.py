from datetime import datetime
from typing import Annotated
from uuid import UUID

from pydantic import AfterValidator, BaseModel, EmailStr, Field, StringConstraints


def _within_bcrypt_limit(value: str) -> str:
    if len(value.encode("utf-8")) > 72:
        raise ValueError("a senha deve ter no máximo 72 bytes")
    return value


Email = Annotated[EmailStr, AfterValidator(str.lower), Field(max_length=255)]


class RegisterIn(BaseModel):
    invite_code: str
    name: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=200)]
    email: Email
    password: Annotated[str, Field(min_length=8), AfterValidator(_within_bcrypt_limit)]


class LoginIn(BaseModel):
    email: Email
    password: Annotated[str, AfterValidator(_within_bcrypt_limit)]


class UserOut(BaseModel):
    id: UUID
    name: str
    email: str
    created_at: datetime


class TokenOut(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"

from datetime import datetime

from pydantic import BaseModel, SecretStr

from backend.models import Sender


class Login(BaseModel):
    role: Sender
    email: str
    password: SecretStr


class Token(BaseModel):
    access_token: str
    expires_in: int
    token_type: str = "bearer"


class Identity(BaseModel):
    role: Sender
    id: int


class Profile(Identity):
    name: str
    email: str
    last_login_at: datetime | None

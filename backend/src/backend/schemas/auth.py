from datetime import datetime

from pydantic import BaseModel, SecretStr

from backend.models import Sender


class Login(BaseModel):
    role: Sender
    email: str
    password: SecretStr


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class Profile(BaseModel):
    role: Sender
    id: int
    name: str
    email: str
    last_login_at: datetime | None

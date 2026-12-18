from datetime import UTC, datetime, timedelta
from functools import lru_cache
from secrets import token_urlsafe

import jwt
from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerificationError
from sqlalchemy.orm import Session

from backend.core.config import get_settings
from backend.models import Sender
from backend.repositories import accounts
from backend.schemas.auth import Login, Profile, Token

hasher = PasswordHasher()


@lru_cache
def dummy_hash():
    return hasher.hash(token_urlsafe())


def login(db: Session, data: Login) -> Token | None:
    account = accounts.by_email(db, data.role, data.email)
    digest = account.password_hash if account else dummy_hash()
    try:
        hasher.verify(digest, data.password.get_secret_value())
    except (VerificationError, InvalidHashError):
        return None
    if not account or not account.is_active:
        return None

    now = datetime.now(UTC)
    token = jwt.encode(
        {"sub": str(account.id), "role": data.role, "exp": now + timedelta(hours=1)},
        get_settings().jwt_secret.get_secret_value(), algorithm="HS256",
    )
    account.last_login_at = now
    db.commit()
    return Token(access_token=token)


def authenticate(db: Session, token: str) -> Profile | None:
    try:
        claims = jwt.decode(
            token, get_settings().jwt_secret.get_secret_value(),
            algorithms=["HS256"], options={"require": ["sub", "role", "exp"]},
        )
        role = Sender(claims["role"])
        account_id = int(claims["sub"])
    except (jwt.InvalidTokenError, ValueError, TypeError):
        return None
    account = accounts.active_account(db, role, account_id)
    if account:
        return Profile(role=role, id=account.id, name=account.name,
                       email=account.email, last_login_at=account.last_login_at)
    return None

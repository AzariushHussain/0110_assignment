from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from functools import lru_cache
from hashlib import sha256
from secrets import token_urlsafe
from uuid import UUID, uuid4

import jwt
from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerificationError
from sqlalchemy.orm import Session

from backend.core.config import get_settings
from backend.models import LoginSession, RefreshToken, Sender
from backend.repositories import accounts, sessions
from backend.schemas.auth import Identity, Login, Profile, Token

hasher = PasswordHasher()


@dataclass(frozen=True, repr=False)
class TokenPair:
    access: Token
    refresh: str
    max_age: int


@lru_cache
def dummy_hash():
    return hasher.hash(token_urlsafe())


def owner(login_session: LoginSession) -> tuple[Sender, int]:
    if login_session.client_id is not None:
        return Sender.CLIENT, login_session.client_id
    return Sender.STUDIO, login_session.studio_id


def issue_pair(db: Session, session: LoginSession, now: datetime) -> TokenPair:
    settings = get_settings()
    access_ttl = timedelta(minutes=settings.access_token_minutes)
    refresh_ttl = timedelta(days=settings.refresh_token_days)
    session.expires_at = now + refresh_ttl
    db.add(session)
    db.flush()

    role, account_id = owner(session)
    access = jwt.encode(
        {"sub": str(account_id), "role": role, "sid": str(session.id),
         "jti": str(uuid4()), "iat": now, "exp": now + access_ttl},
        settings.jwt_secret.get_secret_value(), algorithm="HS256",
    )
    refresh = token_urlsafe(32)
    db.add(RefreshToken(digest=sha256(refresh.encode()).digest(),
                        session_id=session.id, expires_at=session.expires_at))
    return TokenPair(Token(access_token=access, expires_in=int(access_ttl.total_seconds())),
                     refresh, int(refresh_ttl.total_seconds()))


def login(db: Session, data: Login) -> TokenPair | None:
    account = accounts.by_email(db, data.role, data.email)
    digest = account.password_hash if account else dummy_hash()
    try:
        hasher.verify(digest, data.password.get_secret_value())
    except (VerificationError, InvalidHashError):
        return None
    if not account or not account.is_active:
        return None

    now = datetime.now(UTC)
    sessions.clear_expired(db, now)
    session = LoginSession()
    if data.role == Sender.CLIENT:
        session.client_id = account.id
    else:
        session.studio_id = account.id
    pair = issue_pair(db, session, now)
    account.last_login_at = now
    db.commit()
    return pair


def refresh(db: Session, credential: str) -> TokenPair | None:
    locked = sessions.lock_token(db, sha256(credential.encode()).digest())
    if not locked:
        return None
    session, token = locked
    now = datetime.now(UTC)
    if token.expires_at <= now:
        return None
    # A second use cannot be distinguished from theft. Revoke this login only.
    if (token.used_at is not None or session.expires_at <= now
            or not accounts.active_account(db, *owner(session))):
        db.delete(session)
        db.commit()
        return None

    token.used_at = now
    sessions.prune_history(db, session.id, now)
    pair = issue_pair(db, session, now)
    db.commit()
    return pair


def logout(db: Session, credential: str):
    locked = sessions.lock_token(db, sha256(credential.encode()).digest())
    if locked:
        db.delete(locked[0])
        db.commit()


def authenticate(token: str) -> Identity | None:
    try:
        claims = jwt.decode(
            token, get_settings().jwt_secret.get_secret_value(),
            algorithms=["HS256"], options={"require": ["sub", "role", "exp", "sid", "jti", "iat"]},
        )
        UUID(str(claims["sid"]))
        return Identity(role=claims["role"], id=int(claims["sub"]))
    except (jwt.InvalidTokenError, ValueError, TypeError):
        return None


def profile(db: Session, user: Identity) -> Profile | None:
    account = accounts.active_account(db, user.role, user.id)
    if account:
        return Profile(role=user.role, id=account.id, name=account.name,
                       email=account.email, last_login_at=account.last_login_at)
    return None

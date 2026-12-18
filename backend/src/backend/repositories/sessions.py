from datetime import datetime
from uuid import UUID

from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from backend.models import LoginSession, RefreshToken


def lock_token(db: Session, digest: bytes):
    # Serialize all refresh/logout attempts for this login, including replay
    # of older credentials. Read the token state only after acquiring the lock.
    login = db.scalar(
        select(LoginSession)
        .where(LoginSession.id == select(RefreshToken.session_id)
               .where(RefreshToken.digest == digest).scalar_subquery())
        .with_for_update()
    )
    if login is None:
        return None
    token = db.get(RefreshToken, digest)
    return (login, token) if token else None


def clear_expired(db: Session, now: datetime):
    db.execute(delete(LoginSession).where(LoginSession.expires_at <= now))


def prune_history(db: Session, sid: UUID, now: datetime):
    db.execute(delete(RefreshToken).where(
        RefreshToken.session_id == sid, RefreshToken.expires_at <= now,
    ))

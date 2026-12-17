from datetime import datetime

from sqlalchemy import String, true
from sqlalchemy.orm import Mapped, mapped_column

from .base import Record


class Account(Record):
    """Common login fields for separate client and studio accounts."""

    __abstract__ = True

    name: Mapped[str] = mapped_column(String(200))
    email: Mapped[str] = mapped_column(
        String(320), deferred=True, deferred_raiseload=True
    )
    password_hash: Mapped[str] = mapped_column(deferred=True, deferred_raiseload=True)
    is_active: Mapped[bool] = mapped_column(server_default=true())
    last_login_at: Mapped[datetime | None]

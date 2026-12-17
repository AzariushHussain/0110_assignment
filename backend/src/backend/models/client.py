from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import Index, String, text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .account import Account

if TYPE_CHECKING:
    from .inquiry import Inquiry


class Client(Account):
    __tablename__ = "clients"
    __table_args__ = (Index("uq_clients_email", text("lower(email)"), unique=True),)

    phone: Mapped[str] = mapped_column(String(32), deferred=True, deferred_raiseload=True)
    inquiries: Mapped[list[Inquiry]] = relationship(back_populates="client")

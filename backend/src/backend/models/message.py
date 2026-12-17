from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import CheckConstraint, Enum, ForeignKey, Index
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import Record
from .enums import Sender, enum_values

if TYPE_CHECKING:
    from .inquiry import Inquiry


class Message(Record):
    __tablename__ = "messages"
    __table_args__ = (
        CheckConstraint("btrim(body) <> ''", name="nonempty_message"),
        Index("ix_thread", "inquiry_id", "created_at", "id"),
    )

    inquiry_id: Mapped[int] = mapped_column(ForeignKey("inquiries.id"))
    sender: Mapped[Sender] = mapped_column(
        Enum(Sender, name="sender", values_callable=enum_values)
    )
    body: Mapped[str]

    inquiry: Mapped[Inquiry] = relationship(back_populates="messages")

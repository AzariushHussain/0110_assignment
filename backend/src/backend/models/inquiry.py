from __future__ import annotations

from datetime import datetime, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

from sqlalchemy import CheckConstraint, Enum, ForeignKey, Index, String, func, select
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import Record
from .client import Client
from .enums import InquiryStatus, ProjectType, enum_values, project_type_enum

if TYPE_CHECKING:
    from .message import Message
    from .studio import Studio


class Inquiry(Record):
    __tablename__ = "inquiries"
    __table_args__ = (
        CheckConstraint("budget > 0", name="positive_budget"),
        CheckConstraint("btrim(city) <> '' AND btrim(timeline) <> '' AND "
                        "btrim(description) <> ''", name="nonempty_brief"),
        Index("ix_inbox", "studio_id", "created_at"),
        Index("ix_inbox_status", "studio_id", "status", "created_at"),
    )

    studio_id: Mapped[int] = mapped_column(ForeignKey("studios.id"))
    client_id: Mapped[int] = mapped_column(ForeignKey("clients.id"), index=True)
    project_type: Mapped[ProjectType] = mapped_column(project_type_enum)
    city: Mapped[str] = mapped_column(String(150))
    budget: Mapped[Decimal]
    timeline: Mapped[str] = mapped_column(String(200))
    description: Mapped[str]
    status: Mapped[InquiryStatus] = mapped_column(
        Enum(InquiryStatus, name="inquiry_status", values_callable=enum_values),
        server_default="new",
    )
    contact_shared_at: Mapped[datetime | None]
    first_replied_at: Mapped[datetime | None]

    studio: Mapped[Studio] = relationship(back_populates="inquiries")
    client: Mapped[Client] = relationship(back_populates="inquiries")
    messages: Mapped[list[Message]] = relationship(
        back_populates="inquiry", order_by="(Message.created_at, Message.id)"
    )

    @classmethod
    def median_first_reply(cls, studio_id: int):
        """Return a query for the median reply interval, or NULL if none qualify."""
        now = func.now()
        return select(
            func.percentile_cont(0.5).within_group(cls.first_replied_at - cls.created_at)
        ).where(
            cls.studio_id == studio_id,
            cls.created_at.between(now - timedelta(days=30), now),
            cls.first_replied_at.is_not(None),
        )

    @classmethod
    def shared_contact(cls, inquiry_id: int, studio_id: int):
        """Select contact fields only for a consenting inquiry owned by this studio."""
        return (
            select(Client.email, Client.phone)
            .join(cls, cls.client_id == Client.id)
            .where(
                cls.id == inquiry_id,
                cls.studio_id == studio_id,
                cls.contact_shared_at.is_not(None),
            )
        )

    @property
    def outside_criteria(self) -> bool:
        return (
            self.budget < self.studio.minimum_budget
            or self.project_type not in self.studio.project_types
        )

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from sqlalchemy import CheckConstraint, Index, text
from sqlalchemy.dialects.postgresql import ARRAY
from sqlalchemy.ext.mutable import MutableList
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .account import Account
from .enums import ProjectType, project_type_enum

if TYPE_CHECKING:
    from .inquiry import Inquiry


class Studio(Account):
    __tablename__ = "studios"
    __table_args__ = (
        Index("uq_studios_email", text("lower(email)"), unique=True),
        CheckConstraint("minimum_budget >= 0", name="nonnegative_minimum"),
        CheckConstraint("array_position(project_types, NULL) IS NULL", name="valid_types"),
    )

    project_types: Mapped[list[ProjectType]] = mapped_column(
        MutableList.as_mutable(ARRAY(project_type_enum))
    )
    minimum_budget: Mapped[Decimal]

    inquiries: Mapped[list[Inquiry]] = relationship(back_populates="studio")

from datetime import datetime
from decimal import Decimal

from pydantic import Field

from backend.models import InquiryStatus, ProjectType, Sender

from .base import AppBaseModel


class Brief(AppBaseModel):
    studio_id: int = Field(gt=0, le=2147483647)
    project_type: ProjectType
    city: str = Field(min_length=1, max_length=150)
    budget: Decimal = Field(gt=0, max_digits=16, decimal_places=2)
    timeline: str = Field(min_length=1, max_length=200)
    description: str = Field(min_length=1)


class Summary(Brief):
    id: int
    created_at: datetime
    status: InquiryStatus
    outside_criteria: bool
    contact_shared_at: datetime | None
    first_replied_at: datetime | None


class NewMessage(AppBaseModel):
    body: str = Field(min_length=1)


class MessageView(NewMessage):
    id: int
    sender: Sender
    created_at: datetime


class Contact(AppBaseModel):
    email: str
    phone: str


class Detail(Summary):
    messages: list[MessageView]
    contact: Contact | None = None


class StatusUpdate(AppBaseModel):
    status: InquiryStatus


class ReplyStats(AppBaseModel):
    median_seconds: float | None

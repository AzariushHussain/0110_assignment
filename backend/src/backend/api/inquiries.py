from typing import Annotated

from fastapi import APIRouter, Path, Query

from backend.models import InquiryStatus
from backend.schemas.inquiry import (
    Brief, Detail, MessageView, NewMessage, ReplyStats, StatusUpdate, Summary,
)
from backend.services import inquiries

from .dependencies import ClientUser, Database, StudioUser, User

router = APIRouter(prefix="/inquiries", tags=["inquiries"])
InquiryId = Annotated[int, Path(gt=0, le=2147483647)]


@router.get("")
def list_inquiries(
    db: Database, user: User, status: InquiryStatus | None = None,
    limit: int = Query(50, ge=1, le=100), offset: int = Query(0, ge=0),
) -> list[Summary]:
    return inquiries.inbox(db, user, status, limit, offset)


@router.post("", status_code=201)
def create(brief: Brief, db: Database, user: ClientUser) -> Summary:
    return inquiries.create(db, user, brief)


@router.get("/reply-stats")
def reply_stats(db: Database, user: StudioUser) -> ReplyStats:
    """Median time to first studio reply for inquiries created in the past 30 days."""
    return inquiries.reply_stats(db, user)


@router.get("/{inquiry_id}")
def detail(inquiry_id: InquiryId, db: Database, user: User) -> Detail:
    return inquiries.detail(db, user, inquiry_id)


@router.post("/{inquiry_id}/messages", status_code=201)
def send_message(inquiry_id: InquiryId, data: NewMessage, db: Database, user: User) -> MessageView:
    return inquiries.send_message(db, user, inquiry_id, data.body)


@router.post("/{inquiry_id}/share-contact")
def share_contact(inquiry_id: InquiryId, db: Database, user: ClientUser) -> Summary:
    return inquiries.share_contact(db, user, inquiry_id)


@router.delete("/{inquiry_id}/share-contact")
def revoke_contact(inquiry_id: InquiryId, db: Database, user: ClientUser) -> Summary:
    return inquiries.revoke_contact(db, user, inquiry_id)


@router.patch("/{inquiry_id}/status")
def update_status(inquiry_id: InquiryId, data: StatusUpdate, db: Database, user: StudioUser) -> Summary:
    return inquiries.update_status(db, user, inquiry_id, data.status)

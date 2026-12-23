from datetime import UTC, datetime

from sqlalchemy.orm import Session

from backend.models import Inquiry, InquiryStatus, Message, Sender
from backend.repositories import inquiries as repo
from backend.schemas.auth import Identity
from backend.schemas.inquiry import Brief, Contact, Detail, ReplyStats


class NotFound(Exception):
    pass


def inbox(db: Session, user: Identity, status: InquiryStatus | None, limit: int, offset: int):
    return repo.inbox(db, user, status, limit, offset)


def get_owned(db: Session, user: Identity, inquiry_id: int, *, lock: bool = False):
    inquiry = repo.find(db, user, inquiry_id, lock=lock)
    if inquiry is None:
        raise NotFound("Inquiry not found")
    return inquiry


def create(db: Session, user: Identity, brief: Brief):
    studio = repo.active_studio(db, brief.studio_id)
    if studio is None:
        raise NotFound("Studio not found")
    inquiry = Inquiry(client_id=user.id, studio=studio, **brief.model_dump())
    db.add(inquiry)
    db.commit()
    return inquiry


def detail(db: Session, user: Identity, inquiry_id: int):
    inquiry = get_owned(db, user, inquiry_id)
    result = Detail.model_validate(inquiry)
    if user.role == Sender.STUDIO and inquiry.contact_shared_at:
        contact = repo.contact(db, inquiry.id, user.id)
        if contact:
            result.contact = Contact.model_validate(contact)
    return result


def send_message(db: Session, user: Identity, inquiry_id: int, body: str):
    inquiry = get_owned(db, user, inquiry_id, lock=True)
    if user.role == Sender.STUDIO and inquiry.status == InquiryStatus.NEW:
        inquiry.status = InquiryStatus.REPLIED
    message = Message(inquiry_id=inquiry.id, sender=user.role, body=body)
    db.add(message)
    db.commit()
    return message


def share_contact(db: Session, user: Identity, inquiry_id: int):
    inquiry = get_owned(db, user, inquiry_id, lock=True)
    if inquiry.contact_shared_at is None:
        inquiry.contact_shared_at = datetime.now(UTC)
    db.commit()
    return inquiry


def revoke_contact(db: Session, user: Identity, inquiry_id: int):
    inquiry = get_owned(db, user, inquiry_id, lock=True)
    inquiry.contact_shared_at = None
    db.commit()
    return inquiry


def update_status(db: Session, user: Identity, inquiry_id: int, status: InquiryStatus):
    inquiry = get_owned(db, user, inquiry_id, lock=True)
    inquiry.status = status
    db.commit()
    return inquiry


def reply_stats(db: Session, user: Identity):
    interval = repo.median(db, user.id)
    return ReplyStats(median_seconds=interval.total_seconds() if interval is not None else None)

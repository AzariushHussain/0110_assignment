from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload, selectinload

from backend.models import Inquiry, InquiryStatus, Sender, Studio
from backend.schemas.auth import Identity


def owned(user: Identity):
    owner = Inquiry.client_id if user.role == Sender.CLIENT else Inquiry.studio_id
    return select(Inquiry).where(owner == user.id)


def inbox(db: Session, user: Identity, status: InquiryStatus | None, limit: int, offset: int):
    query = owned(user).options(joinedload(Inquiry.studio))
    if status:
        query = query.where(Inquiry.status == status)
    return db.scalars(
        query.order_by(Inquiry.created_at.desc(), Inquiry.id.desc()).limit(limit).offset(offset)
    ).all()


def find(db: Session, user: Identity, inquiry_id: int, *, lock: bool = False):
    query = owned(user).where(Inquiry.id == inquiry_id)
    if lock:
        query = query.with_for_update()
    else:
        query = query.options(joinedload(Inquiry.studio), selectinload(Inquiry.messages))
    return db.scalar(query)


def active_studio(db: Session, studio_id: int):
    return db.scalar(select(Studio).where(Studio.id == studio_id, Studio.is_active))


def contact(db: Session, inquiry_id: int, studio_id: int):
    return db.execute(Inquiry.shared_contact(inquiry_id, studio_id)).one_or_none()


def median(db: Session, studio_id: int):
    return db.scalar(Inquiry.median_first_reply(studio_id))

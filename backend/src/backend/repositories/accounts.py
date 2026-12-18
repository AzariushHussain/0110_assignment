from sqlalchemy import func, select
from sqlalchemy.orm import Session, undefer

from backend.models import Client, Sender, Studio

ACCOUNTS = {Sender.CLIENT: Client, Sender.STUDIO: Studio}


def by_email(db: Session, role: Sender, email: str):
    model = ACCOUNTS[role]
    return db.scalar(
        select(model).where(func.lower(model.email) == email.strip().lower())
        .options(undefer(model.password_hash))
    )


def active_account(db: Session, role: Sender, account_id: int):
    model = ACCOUNTS[role]
    return db.scalar(
        select(model).where(model.id == account_id, model.is_active)
        .options(undefer(model.email))
    )

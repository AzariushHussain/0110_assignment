from sqlalchemy import func, select
from sqlalchemy.orm import Session

from backend.models import Studio


def active(db: Session):
    return db.execute(
        select(Studio.id, Studio.name, Studio.project_types, Studio.minimum_budget)
        .where(Studio.is_active)
        .order_by(func.lower(Studio.name), Studio.id)
    )

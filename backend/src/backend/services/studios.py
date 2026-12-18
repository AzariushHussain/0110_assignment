from sqlalchemy.orm import Session

from backend.repositories import studios
from backend.schemas.studio import StudioSummary


def list_available(db: Session) -> list[StudioSummary]:
    return [StudioSummary.model_validate(row) for row in studios.active(db)]

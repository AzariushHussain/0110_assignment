from fastapi import APIRouter

from backend.schemas.studio import StudioSummary
from backend.services import studios

from .dependencies import Database

router = APIRouter(prefix="/studios", tags=["studios"])


@router.get("")
def list_studios(db: Database) -> list[StudioSummary]:
    """List all active studios in alphabetical order."""
    return studios.list_available(db)

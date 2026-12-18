from decimal import Decimal

from backend.models import ProjectType

from .base import AppBaseModel


class StudioSummary(AppBaseModel):
    id: int
    name: str
    project_types: list[ProjectType]
    minimum_budget: Decimal

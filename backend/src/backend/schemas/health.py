from datetime import datetime

from pydantic import Field

from backend.core.config import get_settings
from backend.models.models import AppBaseModel


class HealthResponse(AppBaseModel):
    """Health check response."""

    status: str = "ok"
    timestamp: datetime = Field(
        default_factory=datetime.now,
        description="The timestamp when the health check was performed.",
    )
    environment: str = Field(
        default_factory=lambda: get_settings().app_env,
        description="The current application environment.",
    )
    version: str = Field(
        default_factory=lambda: get_settings().app_version,
        description="The current application version.",
    )

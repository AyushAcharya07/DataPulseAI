from datetime import datetime
from typing import Any
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class HealthResponse(BaseModel):
    """Response schema for the API health endpoint."""

    status: str
    application: str


class PipelineResponse(BaseModel):
    """Public response schema for a registered pipeline."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    pipeline_id: UUID
    pipeline_name: str
    description: str | None = None
    status: str
    configuration: dict[str, Any] = Field(default_factory=dict)
    created_at: datetime
    updated_at: datetime

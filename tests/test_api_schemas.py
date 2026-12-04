from datetime import UTC, datetime
from uuid import UUID

import pytest
from pydantic import ValidationError

from datapulse.api.schemas import HealthResponse, PipelineResponse


def test_health_response_schema():
    response = HealthResponse(
        status="healthy",
        application="DataPulse AI",
    )

    assert response.status == "healthy"
    assert response.application == "DataPulse AI"


def test_pipeline_response_schema():
    pipeline_id = UUID("44a9cb16-18be-4fd2-b5fb-db7f6b9ed2de")
    timestamp = datetime.now(UTC)

    response = PipelineResponse(
        id=1,
        pipeline_id=pipeline_id,
        pipeline_name="Customer ETL",
        description="Customer data processing",
        status="ACTIVE",
        configuration={"input_format": "csv"},
        created_at=timestamp,
        updated_at=timestamp,
    )

    assert response.pipeline_id == pipeline_id
    assert response.pipeline_name == "Customer ETL"
    assert response.configuration["input_format"] == "csv"


def test_pipeline_response_rejects_missing_required_fields():
    with pytest.raises(ValidationError):
        PipelineResponse(
            pipeline_name="Customer ETL",
        )

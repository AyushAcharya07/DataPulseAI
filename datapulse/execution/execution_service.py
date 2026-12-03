from datetime import UTC, datetime
from time import perf_counter
from uuid import uuid4

from datapulse.db.execution_repository import save_execution_report
from datapulse.db.pipeline_repository import get_pipeline_by_id


def execute_pipeline(pipeline_function, pipeline_name):
    """Execute a pipeline and persist its execution report."""

    execution_report = pipeline_function()

    database_record_id = save_execution_report(
        execution_report,
        pipeline_name,
    )

    return {
        "execution_report": execution_report,
        "database_record_id": database_record_id,
    }


def execute_registered_pipeline(pipeline_id, pipeline_function):
    """Execute an active registered pipeline and persist its report."""

    # Step 1: Retrieve pipeline metadata
    pipeline = get_pipeline_by_id(pipeline_id)

    if pipeline is None:
        raise LookupError(f"Pipeline not found: {pipeline_id}")

    # Step 2: Validate pipeline status
    if pipeline["status"] != "ACTIVE":
        raise RuntimeError(f"Pipeline '{pipeline['pipeline_name']}' is not active.")

    # Step 3: Execute the pipeline
    started_at = datetime.now(UTC)
    start_time = perf_counter()

    try:
        execution_report = pipeline_function()

    except Exception as error:
        completed_at = datetime.now(UTC)
        duration = round(perf_counter() - start_time, 2)

        execution_report = {
            "execution_id": str(uuid4()),
            "status": "FAILED",
            "started_at": started_at.isoformat(),
            "completed_at": completed_at.isoformat(),
            "duration_seconds": duration,
            "metrics": {
                "source_records": 0,
                "processed_records": 0,
                "records_removed": 0,
            },
            "output_file": None,
            "error": {
                "type": type(error).__name__,
                "message": str(error),
                "stage": "EXECUTION",
            },
        }

    # Step 4: Persist the execution report
    database_record_id = save_execution_report(
        execution_report,
        pipeline["pipeline_name"],
        pipeline_id=pipeline["pipeline_id"],
    )

    return {
        "execution_report": execution_report,
        "database_record_id": database_record_id,
    }

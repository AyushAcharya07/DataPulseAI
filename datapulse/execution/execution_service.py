import json
from datetime import UTC, datetime
from pathlib import Path
from time import perf_counter
from uuid import UUID, uuid4

from datapulse.db.execution_repository import save_execution_report
from datapulse.execution.docker_executor import DockerExecutor
from datapulse.execution.docker_image_builder import DockerImageBuilder
from datapulse.execution.pipeline_resolver import PipelineResolver


def _read_execution_metadata(output_directory):
    """Read and validate the optional pipeline execution report."""

    report_file = output_directory / ".datapulse_execution_report.json"

    if not report_file.exists():
        return {
            "metrics": {
                "source_records": None,
                "processed_records": None,
                "records_removed": None,
            },
            "output_file": None,
        }

    with report_file.open("r", encoding="utf-8") as file:
        report = json.load(file)

    if not isinstance(report, dict):
        raise ValueError("Execution report must contain a JSON object.")

    metrics = report.get("metrics")

    if not isinstance(metrics, dict):
        raise ValueError("Execution report must contain a metrics object.")

    required_metrics = (
        "source_records",
        "processed_records",
        "records_removed",
    )

    validated_metrics = {}

    for metric in required_metrics:
        value = metrics.get(metric)

        if isinstance(value, bool) or not isinstance(value, int) or value < 0:
            raise ValueError(
                f"Execution report metric '{metric}' must be a non-negative integer."
            )

        validated_metrics[metric] = value

    output_file = report.get("output_file")

    if output_file is not None:
        if not isinstance(output_file, str) or not output_file.strip():
            raise ValueError("Execution report output_file must be a non-empty string.")

        output_path = Path(output_file)

        if output_path.is_absolute() or ".." in output_path.parts:
            raise ValueError(
                "Execution report output_file points outside the output directory."
            )

        resolved_output_path = (output_directory / output_path).resolve()

        if not resolved_output_path.is_relative_to(output_directory.resolve()):
            raise ValueError(
                "Execution report output_file points outside the output directory."
            )

        if not resolved_output_path.is_file():
            raise ValueError("Execution report output_file does not exist.")

        output_file = output_path.as_posix()

    return {
        "metrics": validated_metrics,
        "output_file": output_file,
    }


def execute_pipeline(pipeline_function, pipeline_name, *, workspace_id):
    """Execute a generic pipeline and persist it within a workspace."""

    registered_workspace_id = UUID(str(workspace_id))

    execution_report = pipeline_function()

    database_record_id = save_execution_report(
        execution_report,
        pipeline_name,
        workspace_id=registered_workspace_id,
    )

    return {
        "execution_report": execution_report,
        "database_record_id": database_record_id,
    }


def execute_registered_pipeline(
    pipeline_id,
    input_directory,
    output_directory,
    *,
    workspace_id,
    resolver=None,
    image_builder=None,
    docker_executor=None,
):
    """Execute an active registered pipeline inside an isolated Docker container."""

    registered_workspace_id = UUID(str(workspace_id))

    resolver = resolver or PipelineResolver()
    image_builder = image_builder or DockerImageBuilder()
    docker_executor = docker_executor or DockerExecutor()

    # Step 1: Resolve artifacts using both pipeline and workspace identity.
    resolved_pipeline = resolver.resolve_pipeline(
        pipeline_id,
        registered_workspace_id,
    )

    try:
        started_at = datetime.now(UTC)
        start_time = perf_counter()

        # Step 2: Build or reuse the pipeline's Docker image.
        image = image_builder.build_image(resolved_pipeline["dependency_path"])

        # Remove any stale execution report from a previous run.
        output_directory = Path(output_directory).resolve()
        report_file = output_directory / ".datapulse_execution_report.json"
        report_file.unlink(missing_ok=True)

        # Step 3: Execute the pipeline inside Docker.
        execution_result = docker_executor.run_container(
            image=image,
            script_path=resolved_pipeline["script_path"],
            input_directory=input_directory,
            output_directory=output_directory,
        )

        completed_at = datetime.now(UTC)
        duration = round(perf_counter() - start_time, 2)

        # Step 4: Interpret the Docker execution result.
        docker_status = execution_result["status"]

        execution_metadata = {
            "metrics": {
                "source_records": None,
                "processed_records": None,
                "records_removed": None,
            },
            "output_file": None,
        }

        metadata_error = None

        if docker_status == "SUCCESS":
            try:
                execution_metadata = _read_execution_metadata(output_directory)
            except (ValueError, OSError, json.JSONDecodeError) as exc:
                metadata_error = {
                    "type": "MetadataValidationError",
                    "message": str(exc),
                    "stage": "METADATA",
                }

        if docker_status == "SUCCESS":
            execution_status = "SUCCESS"
            error = None

        elif docker_status == "TIMEOUT":
            execution_status = "FAILED"
            error = {
                "type": "TimeoutError",
                "message": execution_result.get("stderr")
                or "Pipeline execution timed out.",
                "stage": "EXECUTION",
            }

        elif docker_status == "FAILED":
            execution_status = "FAILED"
            error = {
                "type": "DockerExecutionError",
                "message": execution_result.get("stderr")
                or execution_result.get("stdout")
                or "Docker pipeline execution failed.",
                "stage": "EXECUTION",
            }

        else:
            raise RuntimeError(f"Unexpected Docker execution status: {docker_status}")

        # Step 5: Construct the execution report.
        execution_report = {
            "execution_id": str(uuid4()),
            "status": execution_status,
            "started_at": started_at.isoformat(),
            "completed_at": completed_at.isoformat(),
            "duration_seconds": duration,
            "metrics": execution_metadata["metrics"],
            "output_file": execution_metadata["output_file"],
            "error": error,
            "metadata_warning": metadata_error,
            "execution_details": execution_result,
        }

        # Step 6: Persist the report in the same workspace used for resolution.
        database_record_id = save_execution_report(
            execution_report,
            resolved_pipeline["pipeline_name"],
            pipeline_id=resolved_pipeline["pipeline_id"],
            workspace_id=registered_workspace_id,
        )

        return {
            "execution_report": execution_report,
            "database_record_id": database_record_id,
        }

    finally:
        # Step 7: Always clean up the resolved pipeline workspace.
        resolver.cleanup_workspace(resolved_pipeline)

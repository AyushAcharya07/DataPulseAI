from datetime import UTC, datetime
from time import perf_counter
from uuid import uuid4

from datapulse.db.execution_repository import save_execution_report
from datapulse.execution.docker_executor import DockerExecutor
from datapulse.execution.docker_image_builder import DockerImageBuilder
from datapulse.execution.pipeline_resolver import PipelineResolver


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


def execute_registered_pipeline(
    pipeline_id,
    input_directory,
    output_directory,
    resolver=None,
    image_builder=None,
    docker_executor=None,
):
    """Execute an active registered pipeline inside an isolated Docker container."""

    resolver = resolver or PipelineResolver()
    image_builder = image_builder or DockerImageBuilder()
    docker_executor = docker_executor or DockerExecutor()

    # Step 1: Resolve registered pipeline artifacts.
    resolved_pipeline = resolver.resolve_pipeline(pipeline_id)

    try:
        started_at = datetime.now(UTC)
        start_time = perf_counter()

        # Step 2: Build or reuse the pipeline's Docker image.
        image = image_builder.build_image(resolved_pipeline["dependency_path"])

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
            "metrics": {
                "source_records": 0,
                "processed_records": 0,
                "records_removed": 0,
            },
            "output_file": None,
            "error": error,
            "execution_details": execution_result,
        }

        # Step 6: Persist the execution report.
        database_record_id = save_execution_report(
            execution_report,
            resolved_pipeline["pipeline_name"],
            pipeline_id=resolved_pipeline["pipeline_id"],
        )

        return {
            "execution_report": execution_report,
            "database_record_id": database_record_id,
        }

    finally:
        # Step 7: Always clean up the resolved workspace.
        resolver.cleanup_workspace(resolved_pipeline)

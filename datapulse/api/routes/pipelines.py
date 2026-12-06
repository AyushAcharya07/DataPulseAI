import json
import tempfile
from pathlib import Path
from typing import Annotated

from fastapi import APIRouter, File, Form, HTTPException, UploadFile, status

from datapulse.api.dependencies import CurrentWorkspace
from datapulse.api.schemas import PipelineResponse
from datapulse.db.pipeline_repository import (
    get_all_pipelines,
    get_pipeline_by_id,
)
from datapulse.services.pipeline_service import register_pipeline_with_files

router = APIRouter()

MAX_SCRIPT_SIZE = 5 * 1024 * 1024
MAX_REQUIREMENTS_SIZE = 1 * 1024 * 1024
UPLOAD_CHUNK_SIZE = 64 * 1024


def _copy_upload_with_limit(
    upload: UploadFile,
    destination: Path,
    *,
    max_size: int,
    file_label: str,
) -> None:
    """Copy an uploaded file while enforcing its maximum size."""

    total_size = 0

    with destination.open("wb") as output:
        while True:
            chunk = upload.file.read(UPLOAD_CHUNK_SIZE)

            if not chunk:
                break

            total_size += len(chunk)

            if total_size > max_size:
                raise HTTPException(
                    status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                    detail=f"{file_label} exceeds the maximum allowed size of "
                    f"{max_size // (1024 * 1024)} MB.",
                )

            output.write(chunk)


@router.get(
    "/",
    response_model=list[PipelineResponse],
    summary="List registered pipelines",
)
def list_pipelines(
    current_workspace: CurrentWorkspace,
):
    """Retrieve pipelines belonging to the selected workspace."""

    workspace_id = current_workspace["workspace_id"]

    return get_all_pipelines(workspace_id)


@router.post(
    "/",
    response_model=PipelineResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Register a new pipeline",
)
def create_pipeline(
    pipeline_name: Annotated[str, Form()],
    script: Annotated[UploadFile, File()],
    current_workspace: CurrentWorkspace,
    description: Annotated[str | None, Form()] = None,
    requirements: Annotated[UploadFile | None, File()] = None,
    configuration: Annotated[str, Form()] = "{}",
):
    """Register a pipeline inside the authenticated user's workspace."""

    workspace_id = current_workspace["workspace_id"]

    if not pipeline_name.strip():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Pipeline name cannot be empty.",
        )

    if not script.filename or Path(script.filename).suffix.lower() != ".py":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Pipeline script must have a .py extension.",
        )

    if requirements is not None:
        if requirements.filename != "requirements.txt":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Dependency file must be named requirements.txt.",
            )

    try:
        parsed_configuration = json.loads(configuration)

        if not isinstance(parsed_configuration, dict):
            raise ValueError("Configuration must be a JSON object.")

    except (json.JSONDecodeError, ValueError) as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc

    try:
        with tempfile.TemporaryDirectory() as temp_directory:
            temp_path = Path(temp_directory)

            script_path = temp_path / "pipeline.py"

            _copy_upload_with_limit(
                script,
                script_path,
                max_size=MAX_SCRIPT_SIZE,
                file_label="Pipeline script",
            )

            dependency_path = None

            if requirements is not None:
                dependency_path = temp_path / "requirements.txt"

                _copy_upload_with_limit(
                    requirements,
                    dependency_path,
                    max_size=MAX_REQUIREMENTS_SIZE,
                    file_label="Requirements file",
                )

            result = register_pipeline_with_files(
                pipeline_name=pipeline_name.strip(),
                script_path=script_path,
                workspace_id=workspace_id,
                description=description,
                dependency_path=dependency_path,
                configuration=parsed_configuration,
            )

        pipeline = get_pipeline_by_id(
            result["pipeline_id"],
            workspace_id=workspace_id,
        )

        if pipeline is None:
            raise RuntimeError("Registered pipeline could not be retrieved.")

        return pipeline

    except (ValueError, FileNotFoundError) as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc

from pathlib import Path
from uuid import uuid4

from datapulse.db.pipeline_repository import register_pipeline
from datapulse.storage.local_storage import LocalStorage


def register_pipeline_with_files(
    pipeline_name,
    script_path,
    description=None,
    dependency_path=None,
    configuration=None,
    storage=None,
    register_function=None,
):
    """Store pipeline artifacts and register the pipeline in PostgreSQL."""

    storage = storage or LocalStorage()
    register_function = register_function or register_pipeline

    script_path = Path(script_path)

    if not script_path.is_file():
        raise FileNotFoundError("Pipeline script not found.")

    if script_path.suffix.lower() != ".py":
        raise ValueError("Pipeline script must have a .py extension.")

    if dependency_path is not None:
        dependency_path = Path(dependency_path)

        if not dependency_path.is_file():
            raise FileNotFoundError("Dependency file not found.")

        if dependency_path.name != "requirements.txt":
            raise ValueError("Dependency file must be named requirements.txt.")

    pipeline_id = uuid4()

    base_key = f"pipelines/{pipeline_id}"

    script_storage_key = f"{base_key}/pipeline.py"

    dependency_storage_key = f"{base_key}/requirements.txt" if dependency_path else None

    stored_keys = []

    try:
        # Store the pipeline script.
        storage.upload_file(script_path, script_storage_key)
        stored_keys.append(script_storage_key)

        # Store optional dependencies.
        if dependency_path:
            storage.upload_file(dependency_path, dependency_storage_key)
            stored_keys.append(dependency_storage_key)

        # Register pipeline metadata in PostgreSQL.
        result = register_function(
            pipeline_name=pipeline_name,
            description=description,
            script_storage_key=script_storage_key,
            dependency_storage_key=dependency_storage_key,
            configuration=configuration or {},
            pipeline_id=pipeline_id,
        )

        return result

    except Exception:
        # Roll back stored artifacts if registration fails.
        for storage_key in reversed(stored_keys):
            try:
                storage.delete_file(storage_key)
            except Exception:
                # Preserve the original registration or upload error.
                pass

        raise

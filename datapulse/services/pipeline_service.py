from pathlib import Path
from uuid import UUID, uuid4

from datapulse.db.pipeline_repository import register_pipeline
from datapulse.storage.local_storage import LocalStorage


def register_pipeline_with_files(
    pipeline_name,
    script_path,
    *,
    workspace_id,
    description=None,
    dependency_path=None,
    configuration=None,
    storage=None,
    register_function=None,
):
    """Store pipeline artifacts and register them in a workspace."""

    registered_workspace_id = UUID(str(workspace_id))

    storage = storage or LocalStorage()
    register_function = register_function or register_pipeline

    script_path = Path(script_path)

    if not script_path.exists():
        raise FileNotFoundError(f"Pipeline script not found: {script_path}")

    if script_path.suffix.lower() != ".py":
        raise ValueError("Pipeline script must have a .py extension.")

    if dependency_path is not None:
        dependency_path = Path(dependency_path)

        if not dependency_path.exists():
            raise FileNotFoundError(f"Dependency file not found: {dependency_path}")

        if dependency_path.name != "requirements.txt":
            raise ValueError("Dependency file must be named requirements.txt.")

    pipeline_id = uuid4()
    base_key = f"pipelines/{pipeline_id}"

    script_storage_key = f"{base_key}/{script_path.name}"
    dependency_storage_key = (
        f"{base_key}/{dependency_path.name}" if dependency_path is not None else None
    )

    stored_keys = []

    try:
        storage.upload_file(script_path, script_storage_key)
        stored_keys.append(script_storage_key)

        if dependency_path is not None:
            storage.upload_file(
                dependency_path,
                dependency_storage_key,
            )
            stored_keys.append(dependency_storage_key)

        result = register_function(
            pipeline_name=pipeline_name,
            workspace_id=registered_workspace_id,
            description=description,
            script_storage_key=script_storage_key,
            dependency_storage_key=dependency_storage_key,
            configuration=configuration or {},
            pipeline_id=pipeline_id,
        )

        return result

    except Exception:
        for storage_key in reversed(stored_keys):
            try:
                storage.delete_file(storage_key)
            except Exception:
                # Preserve the original registration/upload exception.
                pass

        raise

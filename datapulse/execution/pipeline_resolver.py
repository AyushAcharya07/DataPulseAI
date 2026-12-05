import shutil
from pathlib import Path
from uuid import UUID, uuid4

from datapulse.db.pipeline_repository import get_pipeline_by_id
from datapulse.storage.local_storage import LocalStorage


class PipelineResolver:
    """Resolve registered pipeline artifacts within a workspace."""

    def __init__(
        self,
        storage=None,
        workspace_directory="datapulse_workspaces",
    ):
        self.storage = storage or LocalStorage()
        self.workspace_directory = Path(workspace_directory).resolve()
        self.workspace_directory.mkdir(parents=True, exist_ok=True)

    def resolve_pipeline(self, pipeline_id, workspace_id):
        """Download pipeline artifacts after verifying workspace ownership."""

        registered_pipeline_id = UUID(str(pipeline_id))
        registered_workspace_id = UUID(str(workspace_id))

        pipeline = get_pipeline_by_id(
            registered_pipeline_id,
            registered_workspace_id,
        )

        if pipeline is None:
            raise LookupError("Pipeline not found in the specified workspace.")

        if pipeline["status"] != "ACTIVE":
            raise RuntimeError("Pipeline is inactive and cannot be executed.")

        script_storage_key = pipeline["script_storage_key"]

        if not script_storage_key:
            raise RuntimeError("Pipeline script storage key is missing.")

        workspace = (
            self.workspace_directory / str(registered_pipeline_id) / str(uuid4())
        ).resolve()

        if not workspace.is_relative_to(self.workspace_directory):
            raise ValueError("Resolved workspace is outside the workspace directory.")

        script_directory = workspace / "script"
        dependency_directory = workspace / "dependencies"

        try:
            script_directory.mkdir(parents=True, exist_ok=True)

            script_path = script_directory / Path(script_storage_key).name

            self.storage.download_file(
                script_storage_key,
                script_path,
            )

            dependency_path = None
            dependency_storage_key = pipeline["dependency_storage_key"]

            if dependency_storage_key:
                dependency_directory.mkdir(
                    parents=True,
                    exist_ok=True,
                )

                dependency_path = (
                    dependency_directory / Path(dependency_storage_key).name
                )

                self.storage.download_file(
                    dependency_storage_key,
                    dependency_path,
                )

            return {
                "pipeline_id": pipeline["pipeline_id"],
                "workspace_id": registered_workspace_id,
                "pipeline_name": pipeline["pipeline_name"],
                "script_path": script_path,
                "dependency_path": dependency_path,
                "configuration": pipeline["configuration"],
                "workspace_path": workspace,
            }

        except Exception:
            shutil.rmtree(workspace, ignore_errors=True)

            pipeline_workspace = workspace.parent

            try:
                pipeline_workspace.rmdir()
            except OSError:
                pass

            raise

    def cleanup_workspace(self, resolved_pipeline):
        """Remove a previously resolved pipeline workspace."""

        workspace = Path(resolved_pipeline["workspace_path"]).resolve()

        if workspace == self.workspace_directory or not workspace.is_relative_to(
            self.workspace_directory
        ):
            raise ValueError("Workspace is outside the workspace directory.")

        if workspace.exists():
            shutil.rmtree(workspace)
            return True

        return False

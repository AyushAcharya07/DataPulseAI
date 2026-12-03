import shutil
from pathlib import Path
from uuid import uuid4

from datapulse.db.pipeline_repository import get_pipeline_by_id
from datapulse.storage.local_storage import LocalStorage


class PipelineResolver:
    """Resolve registered pipeline artifacts into a local workspace."""

    def __init__(
        self,
        storage=None,
        workspace_directory="datapulse_workspaces",
    ):
        self.storage = storage or LocalStorage()
        self.workspace_directory = Path(workspace_directory).resolve()
        self.workspace_directory.mkdir(parents=True, exist_ok=True)

    def resolve_pipeline(self, pipeline_id):
        """Retrieve a registered pipeline's artifacts into a workspace."""

        pipeline = get_pipeline_by_id(pipeline_id)

        if pipeline is None:
            raise LookupError(f"Pipeline not found: {pipeline_id}")

        if pipeline["status"] != "ACTIVE":
            raise RuntimeError("Cannot resolve an inactive pipeline.")

        script_storage_key = pipeline["script_storage_key"]

        if not script_storage_key:
            raise ValueError("Pipeline does not have a script storage key.")

        workspace = (
            self.workspace_directory / str(pipeline["pipeline_id"]) / str(uuid4())
        )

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

import subprocess
from pathlib import Path
from uuid import uuid4


class DockerExecutor:
    """Execute pipeline scripts inside isolated Docker containers."""

    def __init__(
        self,
        memory_limit="512m",
        cpu_limit=1.0,
        pids_limit=100,
        execution_timeout=300,
    ):
        self.memory_limit = memory_limit
        self.cpu_limit = cpu_limit
        self.pids_limit = pids_limit
        self.execution_timeout = execution_timeout

    def run_container(
        self,
        image,
        script_path,
        input_directory,
        output_directory,
    ):
        """Run a pipeline script inside a restricted Docker container."""

        script_path = Path(script_path).resolve()
        input_directory = Path(input_directory).resolve()
        output_directory = Path(output_directory).resolve()

        if not script_path.is_file():
            raise FileNotFoundError(f"Pipeline script not found: {script_path}")

        if not input_directory.is_dir():
            raise NotADirectoryError(f"Input directory not found: {input_directory}")

        if not output_directory.is_dir():
            raise NotADirectoryError(f"Output directory not found: {output_directory}")

        container_name = f"datapulse-{uuid4().hex[:12]}"

        script_directory = script_path.parent

        command = [
            "docker",
            "run",
            "--rm",
            "--name",
            container_name,
            "--network",
            "none",
            "--memory",
            self.memory_limit,
            "--cpus",
            str(self.cpu_limit),
            "--pids-limit",
            str(self.pids_limit),
            "--read-only",
            "--user",
            "10001:10001",
            "--tmpfs",
            "/tmp:rw,noexec,nosuid,size=64m",
            "--cap-drop",
            "ALL",
            "--security-opt",
            "no-new-privileges",
            "--mount",
            f"type=bind,source={script_directory},target=/app,readonly",
            "--mount",
            f"type=bind,source={input_directory},target=/data/input,readonly",
            "--mount",
            f"type=bind,source={output_directory},target=/data/output",
            "--workdir",
            "/app",
            image,
            "python",
            script_path.name,
        ]

        try:
            result = subprocess.run(
                command,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=self.execution_timeout,
                check=False,
            )

            return {
                "container_name": container_name,
                "exit_code": result.returncode,
                "stdout": result.stdout,
                "stderr": result.stderr,
                "status": "SUCCESS" if result.returncode == 0 else "FAILED",
            }

        except subprocess.TimeoutExpired as error:
            try:
                subprocess.run(
                    ["docker", "rm", "--force", container_name],
                    capture_output=True,
                    text=True,
                    encoding="utf-8",
                    errors="replace",
                    timeout=15,
                    check=False,
                )
            except (subprocess.SubprocessError, OSError):
                pass

            return {
                "container_name": container_name,
                "exit_code": None,
                "stdout": error.stdout or "",
                "stderr": error.stderr or "",
                "status": "TIMEOUT",
            }

import hashlib
import shutil
import subprocess
import tempfile
from pathlib import Path


class DockerImageBuilder:
    """Build reusable Docker images for registered pipelines."""

    def __init__(
        self,
        base_image="python:3.13-slim",
        build_timeout=600,
    ):
        self.base_image = base_image
        self.build_timeout = build_timeout

    def build_image(self, dependency_path=None):
        """Build an execution image using the supplied requirements file."""

        if dependency_path is None:
            return self.base_image

        dependency_path = Path(dependency_path).resolve()

        if not dependency_path.is_file():
            raise FileNotFoundError(f"Requirements file not found: {dependency_path}")

        requirements_content = dependency_path.read_bytes()

        image_hash = hashlib.sha256(
            self.base_image.encode() + requirements_content
        ).hexdigest()[:16]

        image_tag = f"datapulse-pipeline:{image_hash}"

        with tempfile.TemporaryDirectory(
            prefix="datapulse-build-"
        ) as temporary_directory:
            build_context = Path(temporary_directory)

            shutil.copy2(
                dependency_path,
                build_context / "requirements.txt",
            )

            dockerfile = build_context / "Dockerfile"

            dockerfile.write_text(
                f"""FROM {self.base_image}

WORKDIR /app

COPY requirements.txt /tmp/requirements.txt

RUN python -m pip install --no-cache-dir -r /tmp/requirements.txt
""",
                encoding="utf-8",
            )

            command = [
                "docker",
                "build",
                "--tag",
                image_tag,
                "--file",
                str(dockerfile),
                str(build_context),
            ]

            try:
                result = subprocess.run(
                    command,
                    capture_output=True,
                    text=True,
                    encoding="utf-8",
                    errors="replace",
                    timeout=self.build_timeout,
                    check=False,
                )

            except subprocess.TimeoutExpired as error:
                raise TimeoutError(
                    "Docker image build exceeded the allowed time."
                ) from error

            if result.returncode != 0:
                raise RuntimeError(f"Docker image build failed:\n{result.stderr}")

        return image_tag

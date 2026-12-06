import os
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class AuthSettings:
    jwt_secret_key: str
    jwt_algorithm: str
    access_token_expire_minutes: int
    jwt_issuer: str
    jwt_audience: str


def get_auth_settings() -> AuthSettings:
    """Load and validate authentication settings from environment variables."""

    secret_key = os.getenv("JWT_SECRET_KEY", "").strip()
    algorithm = os.getenv("JWT_ALGORITHM", "HS256").strip()
    expiration = os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "15").strip()

    if not secret_key or secret_key == "replace_with_a_secure_random_secret":
        raise ValueError("JWT_SECRET_KEY is missing or uses a placeholder value.")

    if len(secret_key) < 32:
        raise ValueError("JWT_SECRET_KEY must contain at least 32 characters.")

    if algorithm != "HS256":
        raise ValueError("Only HS256 is currently supported.")

    try:
        expiration_minutes = int(expiration)
    except ValueError as exc:
        raise ValueError(
            "ACCESS_TOKEN_EXPIRE_MINUTES must be a valid integer."
        ) from exc

    if expiration_minutes <= 0:
        raise ValueError("Access-token expiration must be greater than zero.")

    return AuthSettings(
        jwt_secret_key=secret_key,
        jwt_algorithm=algorithm,
        access_token_expire_minutes=expiration_minutes,
        jwt_issuer=os.getenv("JWT_ISSUER", "datapulse-ai"),
        jwt_audience=os.getenv("JWT_AUDIENCE", "datapulse-ai-client"),
    )

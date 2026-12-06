import hashlib
import secrets
from datetime import UTC, datetime, timedelta
from uuid import uuid4

import jwt
from jwt import InvalidTokenError

from datapulse.security.config import get_auth_settings


def create_access_token(
    user_id: str,
    expires_delta: timedelta | None = None,
) -> str:
    """Create a short-lived JWT access token for an authenticated user."""

    if not user_id:
        raise ValueError("User ID is required.")

    settings = get_auth_settings()

    now = datetime.now(UTC)
    expires_at = now + (
        expires_delta
        if expires_delta is not None
        else timedelta(minutes=settings.access_token_expire_minutes)
    )

    if expires_at <= now:
        raise ValueError("Token expiration must be in the future.")

    payload = {
        "sub": str(user_id),
        "iat": now,
        "nbf": now,
        "exp": expires_at,
        "jti": str(uuid4()),
        "type": "access",
        "iss": settings.jwt_issuer,
        "aud": settings.jwt_audience,
    }

    return jwt.encode(
        payload,
        settings.jwt_secret_key,
        algorithm=settings.jwt_algorithm,
    )


def decode_access_token(token: str) -> dict | None:
    """Validate an access token and return its claims."""

    if not token:
        return None

    settings = get_auth_settings()

    try:
        payload = jwt.decode(
            token,
            settings.jwt_secret_key,
            algorithms=[settings.jwt_algorithm],
            issuer=settings.jwt_issuer,
            audience=settings.jwt_audience,
            options={
                "require": [
                    "sub",
                    "iat",
                    "nbf",
                    "exp",
                    "jti",
                    "type",
                    "iss",
                    "aud",
                ]
            },
        )
    except InvalidTokenError:
        return None

    if payload.get("type") != "access":
        return None

    return payload


def create_refresh_token() -> str:
    """Generate a cryptographically secure opaque refresh token."""

    return secrets.token_urlsafe(48)


def hash_refresh_token(refresh_token: str) -> str:
    """Return the SHA-256 digest of a refresh token for database storage."""

    if not isinstance(refresh_token, str) or not refresh_token:
        raise ValueError("Refresh token must be a non-empty string.")

    return hashlib.sha256(refresh_token.encode("utf-8")).hexdigest()

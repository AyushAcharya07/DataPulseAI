from datetime import UTC, datetime, timedelta

import jwt
import pytest

from datapulse.security.config import get_auth_settings
from datapulse.security.tokens import (
    create_access_token,
    create_refresh_token,
    decode_access_token,
    hash_refresh_token,
)


@pytest.fixture(autouse=True)
def auth_environment(monkeypatch):
    monkeypatch.setenv(
        "JWT_SECRET_KEY",
        "test-only-secret-key-with-more-than-32-characters",
    )
    monkeypatch.setenv("JWT_ALGORITHM", "HS256")
    monkeypatch.setenv("ACCESS_TOKEN_EXPIRE_MINUTES", "15")
    monkeypatch.setenv("JWT_ISSUER", "datapulse-ai")
    monkeypatch.setenv("JWT_AUDIENCE", "datapulse-ai-client")


def test_auth_settings_load_successfully():
    settings = get_auth_settings()

    assert settings.jwt_algorithm == "HS256"
    assert settings.access_token_expire_minutes == 15


def test_missing_secret_is_rejected(monkeypatch):
    monkeypatch.setenv("JWT_SECRET_KEY", "")

    with pytest.raises(ValueError):
        get_auth_settings()


def test_short_secret_is_rejected(monkeypatch):
    monkeypatch.setenv("JWT_SECRET_KEY", "too-short")

    with pytest.raises(ValueError):
        get_auth_settings()


def test_access_token_creation_and_validation():
    user_id = "test-user-123"

    token = create_access_token(user_id)
    payload = decode_access_token(token)

    assert payload is not None
    assert payload["sub"] == user_id
    assert payload["type"] == "access"


def test_invalid_access_token_is_rejected():
    assert decode_access_token("invalid.token.value") is None


def test_expired_access_token_is_rejected():
    settings = get_auth_settings()

    expired_time = datetime.now(UTC) - timedelta(minutes=5)

    payload = {
        "sub": "test-user-123",
        "iat": expired_time - timedelta(minutes=10),
        "nbf": expired_time - timedelta(minutes=10),
        "exp": expired_time,
        "jti": "expired-test-token",
        "type": "access",
        "iss": settings.jwt_issuer,
        "aud": settings.jwt_audience,
    }

    expired_token = jwt.encode(
        payload,
        settings.jwt_secret_key,
        algorithm=settings.jwt_algorithm,
    )

    assert decode_access_token(expired_token) is None


def test_refresh_token_is_random():
    first_token = create_refresh_token()
    second_token = create_refresh_token()

    assert first_token != second_token
    assert len(first_token) > 40


def test_refresh_token_hash_is_deterministic():
    token = create_refresh_token()

    first_hash = hash_refresh_token(token)
    second_hash = hash_refresh_token(token)

    assert first_hash == second_hash
    assert first_hash != token
    assert len(first_hash) == 64


def test_empty_refresh_token_is_rejected():
    with pytest.raises(ValueError):
        hash_refresh_token("")

from datetime import UTC, datetime
from uuid import uuid4

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from datapulse.api.routes import auth as auth_routes


@pytest.fixture
def client() -> TestClient:
    app = FastAPI()
    app.include_router(auth_routes.router, prefix="/api/v1/auth")
    return TestClient(app)


@pytest.fixture
def sample_user() -> dict:
    now = datetime.now(UTC)

    return {
        "user_id": uuid4(),
        "full_name": "Ayush Acharya",
        "email": "ayush@example.com",
        "is_active": True,
        "email_verified_at": None,
        "created_at": now,
        "updated_at": now,
    }


@pytest.fixture
def sample_workspace(sample_user: dict) -> dict:
    now = datetime.now(UTC)

    return {
        "workspace_id": uuid4(),
        "name": "DataPulse Workspace",
        "is_initial_workspace": True,
        "created_at": now,
        "membership_id": uuid4(),
        "role": "OWNER",
        "joined_at": now,
    }


@pytest.fixture
def sample_tokens() -> dict:
    return {
        "access_token": "test-access-token",
        "refresh_token": "test-refresh-token",
    }


def test_register_success(
    client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
    sample_user: dict,
    sample_tokens: dict,
) -> None:
    workspace = {
        "membership_id": uuid4(),
        "workspace_id": uuid4(),
        "user_id": sample_user["user_id"],
        "role": "OWNER",
        "joined_at": datetime.now(UTC),
        "workspace_name": "DataPulse Workspace",
        "is_initial_workspace": True,
    }

    monkeypatch.setattr(
        auth_routes,
        "register_user",
        lambda **kwargs: {
            "user": sample_user,
            "workspace": workspace,
            "tokens": sample_tokens,
        },
    )

    response = client.post(
        "/api/v1/auth/register",
        json={
            "full_name": "Ayush Acharya",
            "email": "ayush@example.com",
            "password": "StrongPassword123!",
        },
    )

    assert response.status_code == 201
    assert response.json()["user"]["email"] == "ayush@example.com"
    assert response.json()["access_token"] == "test-access-token"
    assert "refresh_token" not in response.json()

    assert auth_routes.REFRESH_COOKIE_NAME in response.cookies
    assert auth_routes.CSRF_COOKIE_NAME in response.cookies


def test_register_duplicate_email(
    client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def raise_duplicate(**kwargs: object) -> None:
        raise auth_routes.EmailAlreadyRegisteredError

    monkeypatch.setattr(auth_routes, "register_user", raise_duplicate)

    response = client.post(
        "/api/v1/auth/register",
        json={
            "full_name": "Ayush Acharya",
            "email": "ayush@example.com",
            "password": "StrongPassword123!",
        },
    )

    assert response.status_code == 409
    assert response.json()["detail"] == ("An account with this email already exists.")


def test_login_success(
    client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
    sample_user: dict,
    sample_workspace: dict,
    sample_tokens: dict,
) -> None:
    monkeypatch.setattr(
        auth_routes,
        "authenticate_user",
        lambda **kwargs: {
            "user": sample_user,
            "workspaces": [sample_workspace],
            "tokens": sample_tokens,
        },
    )

    response = client.post(
        "/api/v1/auth/login",
        json={
            "email": "ayush@example.com",
            "password": "StrongPassword123!",
        },
    )

    assert response.status_code == 200
    assert response.json()["user"]["email"] == "ayush@example.com"
    assert response.json()["access_token"] == "test-access-token"
    assert response.json()["workspaces"][0]["role"] == "OWNER"
    assert "refresh_token" not in response.json()

    assert auth_routes.REFRESH_COOKIE_NAME in response.cookies
    assert auth_routes.CSRF_COOKIE_NAME in response.cookies


def test_login_invalid_credentials(
    client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def raise_invalid(**kwargs: object) -> None:
        raise auth_routes.InvalidCredentialsError

    monkeypatch.setattr(auth_routes, "authenticate_user", raise_invalid)

    response = client.post(
        "/api/v1/auth/login",
        json={
            "email": "ayush@example.com",
            "password": "WrongPassword123!",
        },
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid email or password."


def test_login_inactive_account(
    client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def raise_inactive(**kwargs: object) -> None:
        raise auth_routes.InactiveAccountError

    monkeypatch.setattr(auth_routes, "authenticate_user", raise_inactive)

    response = client.post(
        "/api/v1/auth/login",
        json={
            "email": "ayush@example.com",
            "password": "StrongPassword123!",
        },
    )

    assert response.status_code == 403
    assert response.json()["detail"] == "This account is inactive."


def test_refresh_requires_csrf_token(
    client: TestClient,
) -> None:
    response = client.post(
        "/api/v1/auth/refresh",
        cookies={
            auth_routes.REFRESH_COOKIE_NAME: "test-refresh-token",
            auth_routes.CSRF_COOKIE_NAME: "csrf-cookie-token",
        },
    )

    assert response.status_code == 403
    assert response.json()["detail"] == "CSRF validation failed."


def test_refresh_rejects_mismatched_csrf_tokens(
    client: TestClient,
) -> None:
    response = client.post(
        "/api/v1/auth/refresh",
        cookies={
            auth_routes.REFRESH_COOKIE_NAME: "test-refresh-token",
            auth_routes.CSRF_COOKIE_NAME: "csrf-cookie-token",
        },
        headers={
            auth_routes.CSRF_HEADER_NAME: "different-csrf-token",
        },
    )

    assert response.status_code == 403


def test_refresh_missing_refresh_cookie(
    client: TestClient,
) -> None:
    csrf_token = "matching-csrf-token"

    response = client.post(
        "/api/v1/auth/refresh",
        cookies={
            auth_routes.CSRF_COOKIE_NAME: csrf_token,
        },
        headers={
            auth_routes.CSRF_HEADER_NAME: csrf_token,
        },
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Refresh token is missing."


def test_refresh_success(
    client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(
        auth_routes,
        "refresh_session",
        lambda **kwargs: {
            "user": {"user_id": uuid4()},
            "tokens": {
                "access_token": "new-access-token",
                "refresh_token": "new-refresh-token",
            },
        },
    )

    csrf_token = "matching-csrf-token"

    response = client.post(
        "/api/v1/auth/refresh",
        cookies={
            auth_routes.REFRESH_COOKIE_NAME: "old-refresh-token",
            auth_routes.CSRF_COOKIE_NAME: csrf_token,
        },
        headers={
            auth_routes.CSRF_HEADER_NAME: csrf_token,
        },
    )

    assert response.status_code == 200
    assert response.json()["access_token"] == "new-access-token"
    assert "refresh_token" not in response.json()

    assert auth_routes.REFRESH_COOKIE_NAME in response.cookies
    assert auth_routes.CSRF_COOKIE_NAME in response.cookies


def test_refresh_invalid_token(
    client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def raise_invalid(**kwargs: object) -> None:
        raise auth_routes.InvalidRefreshTokenError

    monkeypatch.setattr(auth_routes, "refresh_session", raise_invalid)

    csrf_token = "matching-csrf-token"

    response = client.post(
        "/api/v1/auth/refresh",
        cookies={
            auth_routes.REFRESH_COOKIE_NAME: "invalid-refresh-token",
            auth_routes.CSRF_COOKIE_NAME: csrf_token,
        },
        headers={
            auth_routes.CSRF_HEADER_NAME: csrf_token,
        },
    )

    assert response.status_code == 401
    assert "invalid or expired" in response.json()["detail"].lower()


def test_logout_success(
    client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    revoked_tokens: list[str] = []

    monkeypatch.setattr(
        auth_routes,
        "logout_user",
        lambda token: revoked_tokens.append(token),
    )

    csrf_token = "matching-csrf-token"

    response = client.post(
        "/api/v1/auth/logout",
        cookies={
            auth_routes.REFRESH_COOKIE_NAME: "test-refresh-token",
            auth_routes.CSRF_COOKIE_NAME: csrf_token,
        },
        headers={
            auth_routes.CSRF_HEADER_NAME: csrf_token,
        },
    )

    assert response.status_code == 200
    assert response.json()["message"] == "Successfully logged out."
    assert revoked_tokens == ["test-refresh-token"]


def test_logout_without_session(
    client: TestClient,
) -> None:
    response = client.post("/api/v1/auth/logout")

    assert response.status_code == 200
    assert response.json()["message"] == "Successfully logged out."


def test_logout_rejects_invalid_csrf(
    client: TestClient,
) -> None:
    response = client.post(
        "/api/v1/auth/logout",
        cookies={
            auth_routes.REFRESH_COOKIE_NAME: "test-refresh-token",
            auth_routes.CSRF_COOKIE_NAME: "csrf-cookie-token",
        },
        headers={
            auth_routes.CSRF_HEADER_NAME: "wrong-token",
        },
    )

    assert response.status_code == 403


def test_me_requires_authentication(
    client: TestClient,
) -> None:
    response = client.get("/api/v1/auth/me")

    assert response.status_code == 401
    assert response.headers["www-authenticate"] == "Bearer"


def test_me_returns_current_user(
    client: TestClient,
    sample_user: dict,
    sample_workspace: dict,
) -> None:
    current_user = {
        "user": sample_user,
        "workspaces": [sample_workspace],
    }

    client.app.dependency_overrides[auth_routes.get_current_authenticated_user] = (
        lambda: current_user
    )

    response = client.get(
        "/api/v1/auth/me",
        headers={"Authorization": "Bearer test-access-token"},
    )

    assert response.status_code == 200
    assert response.json()["user"]["email"] == "ayush@example.com"
    assert len(response.json()["workspaces"]) == 1

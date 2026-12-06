import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from datapulse.api.routes import auth as auth_routes

GENERIC_MESSAGE = (
    "If an account exists with that email address, "
    "password reset instructions will be sent."
)

SUCCESS_MESSAGE = "Your password has been reset successfully. Please sign in again."


@pytest.fixture
def client() -> TestClient:
    app = FastAPI()
    app.include_router(auth_routes.router, prefix="/api/v1/auth")
    return TestClient(app)


def test_forgot_password_existing_account(
    client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    delivered: list[dict[str, str]] = []

    monkeypatch.setattr(
        auth_routes,
        "request_password_reset",
        lambda email: "generated-reset-token",
    )

    monkeypatch.setattr(
        auth_routes,
        "deliver_password_reset_link",
        lambda **kwargs: delivered.append(kwargs),
    )

    response = client.post(
        "/api/v1/auth/forgot-password",
        json={"email": "AYUSH@example.com"},
    )

    assert response.status_code == 200
    assert response.json() == {"message": GENERIC_MESSAGE}

    assert delivered == [
        {
            "email": "ayush@example.com",
            "token": "generated-reset-token",
        }
    ]

    assert "generated-reset-token" not in response.text


def test_forgot_password_unknown_account(
    client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    delivery_calls: list[dict[str, str]] = []

    monkeypatch.setattr(
        auth_routes,
        "request_password_reset",
        lambda email: None,
    )

    monkeypatch.setattr(
        auth_routes,
        "deliver_password_reset_link",
        lambda **kwargs: delivery_calls.append(kwargs),
    )

    response = client.post(
        "/api/v1/auth/forgot-password",
        json={"email": "unknown@example.com"},
    )

    assert response.status_code == 200
    assert response.json() == {"message": GENERIC_MESSAGE}
    assert delivery_calls == []


def test_forgot_password_normalizes_email(
    client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    requested_emails: list[str] = []

    monkeypatch.setattr(
        auth_routes,
        "request_password_reset",
        lambda email: requested_emails.append(email) or None,
    )

    response = client.post(
        "/api/v1/auth/forgot-password",
        json={"email": "  AYUSH@EXAMPLE.COM  "},
    )

    assert response.status_code == 200
    assert requested_emails == ["ayush@example.com"]


def test_forgot_password_rejects_invalid_email(
    client: TestClient,
) -> None:
    response = client.post(
        "/api/v1/auth/forgot-password",
        json={"email": "not-an-email"},
    )

    assert response.status_code == 422


def test_reset_password_success(
    client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    reset_calls: list[dict[str, str]] = []

    monkeypatch.setattr(
        auth_routes,
        "reset_user_password",
        lambda **kwargs: reset_calls.append(kwargs) or True,
    )

    response = client.post(
        "/api/v1/auth/reset-password",
        json={
            "token": "valid-reset-token",
            "new_password": "NewStrongPassword123!",
        },
    )

    assert response.status_code == 200
    assert response.json() == {"message": SUCCESS_MESSAGE}

    assert reset_calls == [
        {
            "token": "valid-reset-token",
            "new_password": "NewStrongPassword123!",
        }
    ]

    assert "datapulse_refresh" in response.headers.get("set-cookie", "")
    assert "datapulse_csrf" in response.headers.get("set-cookie", "")


def test_reset_password_invalid_token(
    client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def raise_invalid(**kwargs: str) -> None:
        raise auth_routes.InvalidPasswordResetTokenError

    monkeypatch.setattr(
        auth_routes,
        "reset_user_password",
        raise_invalid,
    )

    response = client.post(
        "/api/v1/auth/reset-password",
        json={
            "token": "invalid-reset-token",
            "new_password": "NewStrongPassword123!",
        },
    )

    assert response.status_code == 400
    assert response.json()["detail"] == (
        "This password reset link is invalid or has expired."
    )


def test_reset_password_rejects_short_password(
    client: TestClient,
) -> None:
    response = client.post(
        "/api/v1/auth/reset-password",
        json={
            "token": "valid-reset-token",
            "new_password": "short",
        },
    )

    assert response.status_code == 422


def test_reset_password_does_not_return_token(
    client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(
        auth_routes,
        "reset_user_password",
        lambda **kwargs: True,
    )

    response = client.post(
        "/api/v1/auth/reset-password",
        json={
            "token": "secret-reset-token",
            "new_password": "NewStrongPassword123!",
        },
    )

    assert response.status_code == 200
    assert "secret-reset-token" not in response.text

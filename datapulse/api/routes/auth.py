import os
import secrets
from typing import Annotated, Any

from fastapi import (
    APIRouter,
    Cookie,
    Depends,
    Header,
    HTTPException,
    Request,
    Response,
    status,
)

from datapulse.api.dependencies import get_current_authenticated_user
from datapulse.api.schemas import (
    CurrentUserResponse,
    LoginRequest,
    LoginResponse,
    MessageResponse,
    RefreshResponse,
    RegisterRequest,
    RegisterResponse,
)
from datapulse.services.auth_service import (
    EmailAlreadyRegisteredError,
    InactiveAccountError,
    InvalidCredentialsError,
    InvalidRefreshTokenError,
    authenticate_user,
    logout_user,
    refresh_session,
    register_user,
)

router = APIRouter()

REFRESH_COOKIE_NAME = "datapulse_refresh"
CSRF_COOKIE_NAME = "datapulse_csrf"
CSRF_HEADER_NAME = "X-CSRF-Token"

REFRESH_TOKEN_MAX_AGE = 7 * 24 * 60 * 60
AUTH_COOKIE_PATH = "/api/v1/auth"


AuthenticatedUser = Annotated[
    dict[str, Any],
    Depends(get_current_authenticated_user),
]


def _cookie_secure() -> bool:
    """Read the Secure cookie setting from the environment."""
    return os.getenv("AUTH_COOKIE_SECURE", "false").strip().lower() in {
        "1",
        "true",
        "yes",
    }


def _cookie_samesite() -> str:
    """Read and validate the SameSite cookie setting."""
    value = os.getenv("AUTH_COOKIE_SAMESITE", "lax").strip().lower()

    if value not in {"lax", "strict", "none"}:
        raise RuntimeError("AUTH_COOKIE_SAMESITE must be lax, strict, or none.")

    if value == "none" and not _cookie_secure():
        raise RuntimeError(
            "AUTH_COOKIE_SAMESITE=none requires AUTH_COOKIE_SECURE=true."
        )

    return value


def _cookie_options() -> dict[str, Any]:
    """Return common authentication cookie options."""
    return {
        "secure": _cookie_secure(),
        "samesite": _cookie_samesite(),
        "path": AUTH_COOKIE_PATH,
    }


def _set_auth_cookies(
    response: Response,
    refresh_token: str,
) -> None:
    """Set the HttpOnly refresh token and readable CSRF token cookies."""
    csrf_token = secrets.token_urlsafe(32)
    options = _cookie_options()

    response.set_cookie(
        key=REFRESH_COOKIE_NAME,
        value=refresh_token,
        max_age=REFRESH_TOKEN_MAX_AGE,
        httponly=True,
        **options,
    )

    response.set_cookie(
        key=CSRF_COOKIE_NAME,
        value=csrf_token,
        max_age=REFRESH_TOKEN_MAX_AGE,
        httponly=False,
        **options,
    )


def _clear_auth_cookies(response: Response) -> None:
    """Delete authentication cookies using their original cookie paths."""
    options = _cookie_options()

    response.delete_cookie(
        key=REFRESH_COOKIE_NAME,
        httponly=True,
        **options,
    )

    response.delete_cookie(
        key=CSRF_COOKIE_NAME,
        httponly=False,
        **options,
    )


def _validate_csrf_token(
    csrf_cookie: str | None,
    csrf_header: str | None,
) -> None:
    """Validate the double-submit CSRF token."""
    if (
        not csrf_cookie
        or not csrf_header
        or not secrets.compare_digest(csrf_cookie, csrf_header)
    ):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="CSRF validation failed.",
        )


def _request_metadata(request: Request) -> dict[str, str | None]:
    """Extract client metadata for session tracking."""
    return {
        "user_agent": request.headers.get("user-agent"),
        "ip_address": (request.client.host if request.client is not None else None),
    }


def _set_session_cookies(
    response: Response,
    result: dict[str, Any],
) -> None:
    """Set authentication cookies from an auth-service result."""
    refresh_token = result["tokens"]["refresh_token"]
    _set_auth_cookies(response, refresh_token)


@router.post(
    "/register",
    response_model=RegisterResponse,
    status_code=status.HTTP_201_CREATED,
)
def register(
    payload: RegisterRequest,
    request: Request,
    response: Response,
) -> dict[str, Any]:
    """Register a new account and create its initial session."""
    try:
        result = register_user(
            full_name=payload.full_name,
            email=payload.email,
            password=payload.password,
            **_request_metadata(request),
        )
    except EmailAlreadyRegisteredError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An account with this email already exists.",
        ) from None

    _set_session_cookies(response, result)

    return {
        "user": result["user"],
        "workspace": result["workspace"],
        "access_token": result["tokens"]["access_token"],
        "token_type": "bearer",
    }


@router.post(
    "/login",
    response_model=LoginResponse,
)
def login(
    payload: LoginRequest,
    request: Request,
    response: Response,
) -> dict[str, Any]:
    """Authenticate an existing user and create a session."""
    try:
        result = authenticate_user(
            email=payload.email,
            password=payload.password,
            **_request_metadata(request),
        )
    except InvalidCredentialsError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password.",
            headers={"WWW-Authenticate": "Bearer"},
        ) from None
    except InactiveAccountError:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="This account is inactive.",
        ) from None

    _set_session_cookies(response, result)

    return {
        "user": result["user"],
        "workspaces": result["workspaces"],
        "access_token": result["tokens"]["access_token"],
        "token_type": "bearer",
    }


@router.post(
    "/refresh",
    response_model=RefreshResponse,
)
def refresh(
    request: Request,
    response: Response,
    refresh_token: Annotated[
        str | None,
        Cookie(alias=REFRESH_COOKIE_NAME),
    ] = None,
    csrf_cookie: Annotated[
        str | None,
        Cookie(alias=CSRF_COOKIE_NAME),
    ] = None,
    csrf_header: Annotated[
        str | None,
        Header(alias=CSRF_HEADER_NAME),
    ] = None,
) -> dict[str, str]:
    """Rotate the refresh token and issue a new access token."""
    _validate_csrf_token(csrf_cookie, csrf_header)

    if not refresh_token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Refresh token is missing.",
        )

    try:
        result = refresh_session(
            refresh_token=refresh_token,
            **_request_metadata(request),
        )
    except InvalidRefreshTokenError:
        _clear_auth_cookies(response)
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Refresh token is invalid or expired. Please sign in again.",
        ) from None
    except InactiveAccountError:
        _clear_auth_cookies(response)
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="This account is inactive.",
        ) from None

    _set_session_cookies(response, result)

    return {
        "access_token": result["tokens"]["access_token"],
        "token_type": "bearer",
    }


@router.post(
    "/logout",
    response_model=MessageResponse,
)
def logout(
    response: Response,
    refresh_token: Annotated[
        str | None,
        Cookie(alias=REFRESH_COOKIE_NAME),
    ] = None,
    csrf_cookie: Annotated[
        str | None,
        Cookie(alias=CSRF_COOKIE_NAME),
    ] = None,
    csrf_header: Annotated[
        str | None,
        Header(alias=CSRF_HEADER_NAME),
    ] = None,
) -> dict[str, str]:
    """Revoke the current session and clear authentication cookies."""
    if refresh_token:
        _validate_csrf_token(csrf_cookie, csrf_header)
        logout_user(refresh_token)

    _clear_auth_cookies(response)

    return {"message": "Successfully logged out."}


@router.get(
    "/me",
    response_model=CurrentUserResponse,
)
def me(
    current_user: AuthenticatedUser,
) -> dict[str, Any]:
    """Return the authenticated user's account and workspaces."""
    return current_user

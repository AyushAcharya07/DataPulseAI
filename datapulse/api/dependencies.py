from typing import Annotated, Any
from uuid import UUID

from fastapi import Depends, Header, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from datapulse.services.auth_service import (
    InvalidAccessTokenError,
    get_current_user,
)

bearer_scheme = HTTPBearer(auto_error=False)


def get_current_authenticated_user(
    credentials: Annotated[
        HTTPAuthorizationCredentials | None,
        Depends(bearer_scheme),
    ],
) -> dict[str, Any]:
    """Resolve the authenticated user from a Bearer access token."""

    unauthorized = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Authentication required or access token is invalid.",
        headers={"WWW-Authenticate": "Bearer"},
    )

    if credentials is None:
        raise unauthorized

    try:
        return get_current_user(credentials.credentials)
    except InvalidAccessTokenError:
        raise unauthorized from None


AuthenticatedUser = Annotated[
    dict[str, Any],
    Depends(get_current_authenticated_user),
]


def get_current_workspace(
    current_user: AuthenticatedUser,
    workspace_id: Annotated[
        UUID | None,
        Header(alias="X-Workspace-ID"),
    ] = None,
) -> dict[str, Any]:
    """
    Resolve the active workspace and verify user membership.

    Automatically selects the workspace when the user has exactly one.
    Requires explicit workspace selection when multiple workspaces exist.
    """

    user_workspaces = current_user.get("workspaces", [])

    if not user_workspaces:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not belong to any workspace.",
        )

    if workspace_id is None:
        if len(user_workspaces) != 1:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=(
                    "Multiple workspaces are available. "
                    "Specify the X-Workspace-ID header."
                ),
            )

        selected_workspace = user_workspaces[0]

    else:
        selected_workspace = next(
            (
                workspace
                for workspace in user_workspaces
                if UUID(str(workspace["workspace_id"])) == workspace_id
            ),
            None,
        )

        if selected_workspace is None:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You do not have access to this workspace.",
            )

    return {
        "user_id": current_user["user"]["user_id"],
        "workspace_id": selected_workspace["workspace_id"],
        "workspace_name": selected_workspace["name"],
        "role": selected_workspace["role"],
    }


CurrentWorkspace = Annotated[
    dict[str, Any],
    Depends(get_current_workspace),
]

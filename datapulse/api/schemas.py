import re
from datetime import datetime
from typing import Any
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator


class HealthResponse(BaseModel):
    """Response schema for the API health endpoint."""

    status: str
    application: str


# -------------------------------------------------------------------
# Pipeline schemas
# -------------------------------------------------------------------


class PipelineResponse(BaseModel):
    """Public response schema for a registered pipeline."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    pipeline_id: UUID
    workspace_id: UUID
    pipeline_name: str
    description: str | None = None
    status: str
    configuration: dict[str, Any] = Field(default_factory=dict)
    created_at: datetime
    updated_at: datetime


# -------------------------------------------------------------------
# Authentication request schemas
# -------------------------------------------------------------------


class RegisterRequest(BaseModel):
    """Request schema for user registration."""

    full_name: str = Field(min_length=1, max_length=120)
    email: str = Field(min_length=3, max_length=254)
    password: str = Field(min_length=12, max_length=128)

    @field_validator("full_name")
    @classmethod
    def validate_full_name(cls, value: str) -> str:
        value = value.strip()

        if not value:
            raise ValueError("Full name is required.")

        return value

    @field_validator("email")
    @classmethod
    def validate_email(cls, value: str) -> str:
        value = value.strip().lower()
        email_pattern = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"

        if not re.fullmatch(email_pattern, value):
            raise ValueError("A valid email address is required.")

        return value


class LoginRequest(BaseModel):
    """Request schema for user login."""

    email: str = Field(min_length=3, max_length=254)
    password: str = Field(min_length=1, max_length=128)

    @field_validator("email")
    @classmethod
    def validate_email(cls, value: str) -> str:
        value = value.strip().lower()
        email_pattern = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"

        if not re.fullmatch(email_pattern, value):
            raise ValueError("A valid email address is required.")

        return value


class ForgotPasswordRequest(BaseModel):
    """Request schema for initiating password recovery."""

    email: str = Field(min_length=3, max_length=254)

    @field_validator("email")
    @classmethod
    def validate_email(cls, value: str) -> str:
        value = value.strip().lower()
        email_pattern = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"

        if not re.fullmatch(email_pattern, value):
            raise ValueError("A valid email address is required.")

        return value


class ResetPasswordRequest(BaseModel):
    """Request schema for completing password recovery."""

    token: str = Field(min_length=1, max_length=512)
    new_password: str = Field(min_length=12, max_length=128)


# -------------------------------------------------------------------
# Authentication response schemas
# -------------------------------------------------------------------


class AuthUserResponse(BaseModel):
    """Public authenticated-user details."""

    user_id: UUID
    full_name: str
    email: str
    is_active: bool
    email_verified_at: datetime | None = None
    created_at: datetime
    updated_at: datetime


class WorkspaceAssignmentResponse(BaseModel):
    """Workspace assignment returned after registration."""

    membership_id: UUID
    workspace_id: UUID
    user_id: UUID
    role: str
    joined_at: datetime | None = None
    workspace_name: str
    is_initial_workspace: bool


class WorkspaceResponse(BaseModel):
    """Workspace accessible to the authenticated user."""

    workspace_id: UUID
    name: str
    is_initial_workspace: bool
    created_at: datetime
    membership_id: UUID
    role: str
    joined_at: datetime


class RegisterResponse(BaseModel):
    """Successful registration response."""

    user: AuthUserResponse
    workspace: WorkspaceAssignmentResponse
    access_token: str
    token_type: str = "bearer"


class LoginResponse(BaseModel):
    """Successful login response."""

    user: AuthUserResponse
    workspaces: list[WorkspaceResponse]
    access_token: str
    token_type: str = "bearer"


class RefreshResponse(BaseModel):
    """Successful access-token refresh response."""

    access_token: str
    token_type: str = "bearer"


class CurrentUserResponse(BaseModel):
    """Current authenticated user and their accessible workspaces."""

    user: AuthUserResponse
    workspaces: list[WorkspaceResponse]


class MessageResponse(BaseModel):
    """Generic API message response."""

    message: str

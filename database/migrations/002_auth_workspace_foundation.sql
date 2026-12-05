-- DataPulse AI
-- Migration 002: Authentication and workspace foundation

-- =========================================================
-- 1. USER ACCOUNTS
-- =========================================================

CREATE TABLE users (
    user_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    full_name VARCHAR(120) NOT NULL,
    email VARCHAR(320) NOT NULL,
    password_hash TEXT NOT NULL,
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    email_verified_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT chk_users_full_name
        CHECK (length(btrim(full_name)) > 0),

    CONSTRAINT chk_users_email_normalized
    CHECK (
        email = lower(btrim(email))
        AND length(email) > 0
    )
);

CREATE UNIQUE INDEX uq_users_email_lower
    ON users (lower(email));


-- =========================================================
-- 2. WORKSPACES
-- =========================================================

CREATE TABLE workspaces (
    workspace_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(120) NOT NULL,
    is_initial_workspace BOOLEAN NOT NULL DEFAULT FALSE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT chk_workspaces_name
        CHECK (length(btrim(name)) > 0)
);

CREATE UNIQUE INDEX uq_workspaces_initial_workspace
    ON workspaces (is_initial_workspace)
    WHERE is_initial_workspace = TRUE;

INSERT INTO workspaces (name, is_initial_workspace)
VALUES ('DataPulse Workspace', TRUE);


-- =========================================================
-- 3. WORKSPACE MEMBERSHIPS
-- =========================================================

CREATE TABLE workspace_memberships (
    membership_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    workspace_id UUID NOT NULL,
    user_id UUID NOT NULL,
    role VARCHAR(20) NOT NULL,
    joined_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT fk_memberships_workspace
        FOREIGN KEY (workspace_id)
        REFERENCES workspaces (workspace_id)
        ON DELETE CASCADE,

    CONSTRAINT fk_memberships_user
        FOREIGN KEY (user_id)
        REFERENCES users (user_id)
        ON DELETE RESTRICT,

    CONSTRAINT chk_memberships_role
        CHECK (role IN ('OWNER', 'ADMIN', 'MEMBER')),

    CONSTRAINT uq_workspace_membership
        UNIQUE (workspace_id, user_id)
);

CREATE INDEX idx_workspace_memberships_user
    ON workspace_memberships (user_id);

CREATE UNIQUE INDEX uq_workspace_single_owner
    ON workspace_memberships (workspace_id)
    WHERE role = 'OWNER';


-- =========================================================
-- 4. USER SESSIONS
-- =========================================================

CREATE TABLE user_sessions (
    session_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL,
    refresh_token_hash CHAR(64) NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    expires_at TIMESTAMPTZ NOT NULL,
    last_used_at TIMESTAMPTZ,
    revoked_at TIMESTAMPTZ,
    user_agent TEXT,
    ip_address INET,

    CONSTRAINT fk_user_sessions_user
        FOREIGN KEY (user_id)
        REFERENCES users (user_id)
        ON DELETE CASCADE,

    CONSTRAINT uq_user_sessions_token_hash
        UNIQUE (refresh_token_hash),

    CONSTRAINT chk_user_sessions_token_hash
        CHECK (refresh_token_hash ~ '^[0-9a-f]{64}$'),

    CONSTRAINT chk_user_sessions_expiry
        CHECK (expires_at > created_at)
);

CREATE INDEX idx_user_sessions_user
    ON user_sessions (user_id);

CREATE INDEX idx_user_sessions_expiry
    ON user_sessions (expires_at);


-- =========================================================
-- 5. PIPELINE WORKSPACE OWNERSHIP
-- =========================================================

ALTER TABLE pipeline_registry
    ADD COLUMN workspace_id UUID;

UPDATE pipeline_registry
SET workspace_id = workspaces.workspace_id
FROM workspaces
WHERE workspaces.is_initial_workspace = TRUE
  AND pipeline_registry.workspace_id IS NULL;

ALTER TABLE pipeline_registry
    ALTER COLUMN workspace_id SET NOT NULL;

ALTER TABLE pipeline_registry
    ADD CONSTRAINT fk_pipeline_registry_workspace
    FOREIGN KEY (workspace_id)
    REFERENCES workspaces (workspace_id)
    ON DELETE RESTRICT;

CREATE INDEX idx_pipeline_registry_workspace
    ON pipeline_registry (workspace_id);

CREATE UNIQUE INDEX uq_pipeline_registry_id_workspace
    ON pipeline_registry (pipeline_id, workspace_id);


-- =========================================================
-- 6. EXECUTION WORKSPACE OWNERSHIP
-- =========================================================

ALTER TABLE pipeline_executions
    ADD COLUMN workspace_id UUID;

-- Includes historical executions with NULL pipeline_id.
UPDATE pipeline_executions
SET workspace_id = workspaces.workspace_id
FROM workspaces
WHERE workspaces.is_initial_workspace = TRUE
  AND pipeline_executions.workspace_id IS NULL;

ALTER TABLE pipeline_executions
    ALTER COLUMN workspace_id SET NOT NULL;

ALTER TABLE pipeline_executions
    ADD CONSTRAINT fk_pipeline_executions_workspace
    FOREIGN KEY (workspace_id)
    REFERENCES workspaces (workspace_id)
    ON DELETE RESTRICT;

-- Enforce that linked executions and pipelines share a workspace.
-- NULL pipeline_id values remain valid.
ALTER TABLE pipeline_executions
    ADD CONSTRAINT fk_execution_pipeline_workspace
    FOREIGN KEY (pipeline_id, workspace_id)
    REFERENCES pipeline_registry (pipeline_id, workspace_id)
    ON DELETE RESTRICT;

CREATE INDEX idx_pipeline_executions_workspace
    ON pipeline_executions (workspace_id);

CREATE INDEX idx_pipeline_executions_workspace_started
    ON pipeline_executions (workspace_id, started_at DESC);


-- DataPulse AI
-- Migration 003: Password reset foundation

-- =========================================================
-- 1. PASSWORD RESET TOKENS
-- =========================================================

CREATE TABLE password_reset_tokens (
    reset_token_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),

    user_id UUID NOT NULL,

    token_hash CHAR(64) NOT NULL,

    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,

    expires_at TIMESTAMPTZ NOT NULL,

    consumed_at TIMESTAMPTZ,

    revoked_at TIMESTAMPTZ,

    CONSTRAINT fk_password_reset_tokens_user
        FOREIGN KEY (user_id)
        REFERENCES users (user_id)
        ON DELETE CASCADE,

    CONSTRAINT uq_password_reset_tokens_hash
        UNIQUE (token_hash),

    CONSTRAINT chk_password_reset_token_hash
        CHECK (token_hash ~ '^[0-9a-f]{64}$'),

    CONSTRAINT chk_password_reset_token_expiry
        CHECK (expires_at > created_at),

    CONSTRAINT chk_password_reset_token_state
        CHECK (
            NOT (
                consumed_at IS NOT NULL
                AND revoked_at IS NOT NULL
            )
        )
);


-- =========================================================
-- 2. TOKEN LOOKUP INDEX
-- =========================================================

CREATE INDEX idx_password_reset_tokens_user
    ON password_reset_tokens (user_id);


-- =========================================================
-- 3. ACTIVE TOKEN UNIQUENESS
-- =========================================================

CREATE UNIQUE INDEX uq_password_reset_tokens_active_user
    ON password_reset_tokens (user_id)
    WHERE consumed_at IS NULL
      AND revoked_at IS NULL;


-- =========================================================
-- 4. EXPIRATION LOOKUP INDEX
-- =========================================================

CREATE INDEX idx_password_reset_tokens_expiry
    ON password_reset_tokens (expires_at);

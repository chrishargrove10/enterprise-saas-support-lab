\getenv viewer_password ORDERFLOW_VIEWER_PASSWORD
\getenv operator_password ORDERFLOW_OPERATOR_PASSWORD

BEGIN;

CREATE EXTENSION IF NOT EXISTS pgcrypto;

CREATE TABLE IF NOT EXISTS app_users (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    username TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    role TEXT NOT NULL
        CHECK (role IN ('viewer', 'operator')),
    is_active BOOLEAN NOT NULL DEFAULT TRUE
);

CREATE TABLE IF NOT EXISTS sessions (
    token_hash TEXT PRIMARY KEY,
    user_id BIGINT NOT NULL REFERENCES app_users(id),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    expires_at TIMESTAMPTZ NOT NULL
);

INSERT INTO app_users (username, password_hash, role)
VALUES
    (
        'viewer',
        crypt(:'viewer_password', gen_salt('bf', 12)),
        'viewer'
    ),
    (
        'operator',
        crypt(:'operator_password', gen_salt('bf', 12)),
        'operator'
    )
ON CONFLICT (username) DO NOTHING;

GRANT SELECT ON app_users TO orderflow_app;
GRANT SELECT, INSERT, DELETE ON sessions TO orderflow_app;

COMMIT;
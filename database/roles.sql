\getenv app_password POSTGRES_APP_PASSWORD

BEGIN;

DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM pg_roles
        WHERE rolname = 'orderflow_app'
    ) THEN
        CREATE ROLE orderflow_app LOGIN;
    END IF;
END $$;

ALTER ROLE orderflow_app PASSWORD :'app_password';

GRANT CONNECT ON DATABASE orderflow TO orderflow_app;
GRANT USAGE ON SCHEMA public TO orderflow_app;
GRANT SELECT ON customers, orders TO orderflow_app;

GRANT UPDATE (
    status,
    fulfillment_status,
    sync_status,
    last_synced_at
) ON orders TO orderflow_app;

COMMIT;
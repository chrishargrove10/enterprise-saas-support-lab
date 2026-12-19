BEGIN;

CREATE TABLE IF NOT EXISTS customers (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    customer_code TEXT NOT NULL UNIQUE,
    name TEXT NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS orders (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    order_number TEXT NOT NULL UNIQUE,
    customer_id BIGINT NOT NULL REFERENCES customers(id),
    status TEXT NOT NULL DEFAULT 'pending'
        CHECK (status IN (
            'pending', 'processing', 'fulfilled', 'cancelled'
        )),
    fulfillment_ref TEXT NOT NULL UNIQUE,
    fulfillment_status TEXT
        CHECK (fulfillment_status IN (
            'pending', 'in_transit', 'delivered', 'cancelled'
        )),
    sync_status TEXT NOT NULL DEFAULT 'not_synced'
        CHECK (sync_status IN (
            'not_synced', 'synced', 'failed'
        )),
    last_synced_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_orders_customer_id
    ON orders(customer_id);

COMMIT;


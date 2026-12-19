BEGIN;

INSERT INTO customers (customer_code, name)
VALUES
    ('CUST-001', 'Northstar Manufacturing'),
    ('CUST-002', 'Summit Distribution'),
    ('CUST-003', 'Westbridge Technologies'),
    ('CUST-004', 'Cedar Valley Supplies'),
    ('CUST-005', 'Pacific Industrial Group')
ON CONFLICT (customer_code) DO NOTHING;

INSERT INTO orders (
    order_number,
    customer_id,
    status,
    fulfillment_ref,
    created_at
)
SELECT
    'ORD-' || (1000 + n.i),
    c.id,
    CASE n.i % 4
        WHEN 0 THEN 'pending'
        WHEN 1 THEN 'processing'
        WHEN 2 THEN 'fulfilled'
        ELSE 'cancelled'
    END,
    'FUL-' || (1000 + n.i),
    TIMESTAMPTZ '2026-01-01 09:00:00+00'
        + n.i * INTERVAL '1 hour'
FROM generate_series(1, 50) AS n(i)
JOIN customers c
    ON c.customer_code =
        'CUST-' || LPAD(
            (((n.i - 1) % 5) + 1)::TEXT, 3, '0'
        )
ON CONFLICT (order_number) DO NOTHING;

COMMIT;
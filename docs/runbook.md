# OrderFlow Technical Troubleshooting Runbook

## Initial Triage

1. Identify the reported symptom and business impact.
2. Attempt to reproduce the issue.
3. Inspect HTTP status codes and responses.
4. Review application logs and monitoring data.
5. Identify the affected component.
6. Restore functionality and verify recovery.
7. Document findings and communicate the resolution.

## Initial Diagnostic Commands

```powershell
docker compose ps
docker compose logs --tail 50 app
curl.exe -i http://localhost:8000/health/live
curl.exe -i http://localhost:8000/health/ready
```

Inspect Prometheus alerts and the Grafana operations dashboard.

## Authentication and Authorization

### HTTP 401

Verify whether a valid authentication session exists. Reproduce the request using Postman if necessary.

### HTTP 403

Confirm the user's assigned role and whether the requested operation is permitted.

### HTTP 422

Inspect the request payload and application validation rules.

These responses can represent expected application behavior rather than software defects.

## Fulfillment Integration Failures

### HTTP 502 — Provider Unavailable

Inspect the fulfillment container and application logs:

```powershell
docker compose ps fulfillment
docker compose logs --tail 50 fulfillment
docker compose logs --tail 50 app
```

If the fulfillment container has been stopped in the lab:

```powershell
docker compose start fulfillment
```

Retry synchronization and confirm HTTP 200.

### HTTP 504 — Provider Timeout

Review application logs, request latency, and fulfillment service configuration.

If an artificial delay was introduced during lab testing, restore normal behavior:

```powershell
$env:FULFILLMENT_DELAY_SECONDS = "0"
docker compose up -d --force-recreate fulfillment
```

Verify that synchronization succeeds and existing fulfillment information is preserved.

## Database Unavailability

Typical symptoms:

- Application liveness returns HTTP 200.
- Application readiness returns HTTP 503.
- Order operations fail with HTTP 503.
- Grafana displays UP and NOT READY.

Inspect database and application logs:

```powershell
docker compose ps db
docker compose logs --tail 50 db
docker compose logs --tail 50 app
```

If the database was intentionally stopped in the lab, restore it:

```powershell
docker compose start db
```

Verify database health, application readiness and successful order retrieval.

## Application Unavailability

Inspect the application container and Prometheus target status.

If the application container was intentionally stopped:

```powershell
docker compose start app
```

Verify application accessibility, metrics collection and alert recovery.

## Database Performance Diagnostics

Use PostgreSQL query planning to investigate data retrieval:

```sql
EXPLAIN (ANALYZE, BUFFERS)
SELECT *
FROM orders
WHERE order_number = 'ORD-1002';
```

Review scan type, execution time, rows processed and buffer usage.

A sequential scan may be appropriate for small tables even when an index exists.

## Recovery Verification

- Confirm affected services are healthy.
- Repeat the failed operation.
- Verify expected HTTP responses.
- Confirm data integrity.
- Review alert recovery.
- Record the resolution in the support ticket.

## Safety

Recovery commands in this runbook apply to the local OrderFlow lab. Production recovery requires appropriate authorization, change controls and environment-specific procedures.
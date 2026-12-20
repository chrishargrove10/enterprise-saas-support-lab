# OrderFlow Knowledge Base

Customer-facing troubleshooting guidance for common OrderFlow issues.

## Authentication and Permissions

### HTTP 401 — Unauthorized

Cause: Missing, invalid or expired authentication session.

Resolution:

1. Sign out if necessary.
2. Sign in using your assigned credentials.
3. Retry accessing your orders.
4. Contact IT support if the issue persists.

### HTTP 403 — Forbidden

Cause: Insufficient permissions.

Resolution:

1. Confirm your assigned role.
2. Viewer accounts can retrieve orders but cannot modify them.
3. Operator accounts can update and synchronize orders.
4. Request additional permissions through IT support if required.

### HTTP 422 — Invalid Request

Cause: The submitted information does not meet the application's validation requirements.

Resolution:

Use supported order statuses: pending, processing, fulfilled or cancelled.

## Fulfillment Synchronization Failures

### Symptoms

Order synchronization fails with HTTP 502 or HTTP 504.

### Possible Causes

- HTTP 502: OrderFlow could not obtain a valid response from the fulfillment provider.
- HTTP 504: The provider did not respond within the configured timeout.

### Resolution

1. Wait briefly and retry synchronization.
2. Verify that the synchronization status returns to synced.
3. Report persistent issues to IT support, including the affected order number.

Existing fulfillment information is preserved when synchronization fails, but may be outdated until synchronization succeeds.

## Application Availability Issues

### Symptoms

OrderFlow is inaccessible, cannot retrieve orders or returns HTTP 503.

### Possible Causes

- Application service interruption
- Database connectivity failure
- Temporary service unavailability

### Resolution

1. Refresh the application.
2. Check whether other application features are accessible.
3. Retry after a short interval.
4. Contact IT support if the issue persists.

## Submitting a Support Request

Include the affected operation, HTTP status code, error message, approximate occurrence time and business impact.

Never include passwords or session tokens.
# Incident and Service Request Cases

Seven simulated support cases were documented in Jira Service Management.

## Incidents

| Ticket | Scenario | Investigation and Resolution |
|---|---|---|
| OFIT-1 | Fulfillment timeout — HTTP 504 | Identified an artificial fulfillment delay. Restored normal response times and verified successful synchronization. |
| OFIT-2 | Fulfillment provider unavailable — HTTP 502 | Confirmed the fulfillment container was stopped. Restored the service and verified recovery. |
| OFIT-3 | PostgreSQL unavailable — HTTP 503 | Identified a database connectivity failure using logs and readiness monitoring. Restored the database. |
| OFIT-4 | Application unavailable | Detected an intentionally stopped application container using Prometheus availability monitoring. Restarted the application. |

## Service Requests

| Ticket | Scenario | Investigation and Resolution |
|---|---|---|
| OFIT-5 | Authentication failure — HTTP 401 | Confirmed unauthenticated requests were correctly rejected. Provided sign-in guidance. |
| OFIT-6 | Insufficient permissions — HTTP 403 | Verified role-based access control. Provided access request guidance. |
| OFIT-7 | Invalid order status — HTTP 422 | Confirmed request validation was functioning correctly. Provided supported status values. |

## Incident Management Practices

The simulated workflow included:

- Ticket assignment and prioritization
- Technical investigation and internal notes
- Customer-facing resolution communication
- Functional recovery verification
- Ticket resolution
- Knowledge base configuration and documentation

All seven Jira tickets were completed.

## Evidence and Limitations

The incidents were deliberately simulated within the local lab. No real customers or production systems were affected.

Confluence was connected as a knowledge base source, and article creation was attempted. A platform display error prevented full verification of the published article, so reusable troubleshooting guidance is maintained in this repository.

Credentials, session tokens and unsanitized diagnostic evidence are excluded from the public documentation.
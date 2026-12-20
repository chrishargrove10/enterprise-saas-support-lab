# Enterprise SaaS Support & Incident Triage Lab

## Overview

OrderFlow is a simulated B2B SaaS order management platform designed to demonstrate enterprise application support, API troubleshooting, system monitoring, incident management, and service recovery.

The platform integrates with a simulated external fulfillment provider and includes role-based access control, database health checks, operational dashboards, alerting rules, and automated testing.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python / FastAPI | Application backend and REST APIs |
| PostgreSQL | Relational database |
| HTML, CSS, JavaScript | Application frontend |
| Docker Compose | Containerized environment |
| HTTPX | External API communication |
| Prometheus | Metrics collection and alert evaluation |
| Blackbox Exporter | HTTP readiness monitoring |
| Grafana | Operational dashboard |
| Pytest | Automated functional and incident testing |
| Postman | Manual API troubleshooting |
| Chrome DevTools | Frontend network diagnostics |
| Jira Service Management | Incident and service request tracking |
| Confluence | Knowledge base configuration |

## Architecture

```mermaid
flowchart LR
    User[Web Browser] --> App[OrderFlow FastAPI]
    App --> DB[(PostgreSQL)]
    App --> API[Fulfillment API]
    Prometheus -->|Scrapes metrics| App
    Prometheus -->|Collects probe results| Blackbox
    Blackbox -->|Readiness probe| App
    Grafana -->|Queries metrics| Prometheus
```

## Features

- Session-based authentication
- Viewer and Operator roles
- Order retrieval and status updates
- External fulfillment synchronization
- Input validation and database constraints
- Graceful handling of dependency failures
- Application liveness and readiness checks
- HTTP request and latency monitoring
- Prometheus alerting rules
- Grafana operational dashboard
- Automated functional and incident recovery tests

## Getting Started

### Prerequisites

- Docker Desktop with Docker Compose
- Python 3 for automated tests
- Git

### Configuration

For a fresh installation, copy the environment template:

```powershell
Copy-Item .env.example .env
```

Configure the following environment variables in `.env` using local lab credentials:

- POSTGRES_PASSWORD
- POSTGRES_APP_PASSWORD
- ORDERFLOW_VIEWER_PASSWORD
- ORDERFLOW_OPERATOR_PASSWORD

Never commit the populated `.env` file.

### Start the environment

```powershell
docker compose up -d --build
docker compose ps
```

### Local Services

| Service | Address |
|---|---|
| OrderFlow | http://localhost:8000 |
| API documentation | http://localhost:8000/docs |
| Fulfillment API | http://localhost:8001 |
| Prometheus | http://localhost:9090 |
| Grafana | http://localhost:3000 |

## Simulated Support Scenarios

| Scenario | Expected Result |
|---|---|
| Unauthenticated access | HTTP 401 |
| Insufficient permissions | HTTP 403 |
| Invalid order status | HTTP 422 |
| Fulfillment provider unavailable | HTTP 502 |
| Database unavailable | HTTP 503 |
| Fulfillment provider timeout | HTTP 504 |
| Application container stopped | Availability alert |

## Monitoring and Alerting

Prometheus collects application metrics and evaluates alert rules for:

- Application unavailability
- Application readiness failure
- Fulfillment integration failures

The Grafana dashboard displays availability, readiness, HTTP request volume, P95 request latency, and fulfillment failures.

Liveness and readiness are monitored separately to identify situations where the application is running but cannot perform its normal operations.

## Automated Testing

Create a Python virtual environment and install the testing dependencies:

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r tests/requirements.txt
```

Run functional tests:

```powershell
.\.venv\Scripts\python.exe -m pytest -v -m "not incident"
```

Run incident and recovery tests:

```powershell
.\.venv\Scripts\python.exe -m pytest -v -m incident
```

Incident tests intentionally interrupt local lab dependencies and should not be executed against production systems.

### Validated Results

- 21 functional tests passed
- 3 incident and recovery tests passed
- 24 total passing tests

## Support Documentation

- [Knowledge Base](docs/knowledge-base.md)
- [Technical Troubleshooting Runbook](docs/runbook.md)
- [Incident and Service Request Cases](docs/incident-cases.md)

## Project Scope

This project is a local, simulated enterprise environment using synthetic customer and order data. It demonstrates application support and incident management practices rather than a production deployment.
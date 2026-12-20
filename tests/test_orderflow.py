import os
import secrets
import subprocess
import time
from pathlib import Path

import httpx
import pytest
from dotenv import dotenv_values


ROOT = Path(__file__).resolve().parents[1]
BASE_URL = "http://127.0.0.1:8000"
CONFIG = dotenv_values(ROOT / ".env")


@pytest.fixture
def client():
    with httpx.Client(
        base_url=BASE_URL,
        timeout=30,
        trust_env=False,
    ) as session:
        try:
            yield session
        finally:
            if session.cookies.get("session_token"):
                session.post("/api/auth/logout")


def login_as(client, role):
    key = f"ORDERFLOW_{role.upper()}_PASSWORD"
    password = os.getenv(key) or CONFIG.get(key)

    assert password, f"Missing configuration: {key}"

    response = client.post(
        "/api/auth/login",
        json={
            "username": role,
            "password": password,
        },
    )

    assert response.status_code == 200
    assert response.json()["role"] == role
    assert client.cookies.get("session_token")

    return response


@pytest.fixture
def viewer(client):
    login_as(client, "viewer")
    return client


@pytest.fixture
def operator(client):
    login_as(client, "operator")
    return client


def get_order(client, order_number):
    response = client.get(
        "/api/orders",
        params={"limit": 100},
    )

    assert response.status_code == 200

    order = next(
        (
            item for item in response.json()
            if item["order_number"] == order_number
        ),
        None,
    )

    assert order is not None

    return order


# Health and monitoring

def test_liveness(client):
    response = client.get("/health/live")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_readiness(client):
    response = client.get("/health/ready")

    assert response.status_code == 200
    assert response.json()["database"] == "connected"


def test_metrics(client):
    response = client.get("/metrics")

    assert response.status_code == 200
    assert "orderflow_http_requests_total" in response.text
    assert "orderflow_http_request_duration_seconds" in response.text


# Authentication

@pytest.mark.parametrize(
    "method,path,payload",
    [
        ("GET", "/api/auth/me", None),
        ("GET", "/api/orders", None),
        ("PATCH", "/api/orders/ORD-1001", {"status": "pending"}),
        ("POST", "/api/orders/ORD-1002/sync", None),
    ],
)
def test_unauthenticated_access(client, method, path, payload):
    response = client.request(method, path, json=payload)

    assert response.status_code == 401


def test_invalid_credentials(client):
    response = client.post(
        "/api/auth/login",
        json={
            "username": "viewer",
            "password": secrets.token_urlsafe(24),
        },
    )

    assert response.status_code == 401


@pytest.mark.parametrize("role", ["viewer", "operator"])
def test_login_and_role(client, role):
    login_as(client, role)

    response = client.get("/api/auth/me")

    assert response.status_code == 200
    assert response.json()["username"] == role
    assert response.json()["role"] == role


def test_logout_revokes_session(client):
    login_as(client, "viewer")
    token = client.cookies.get("session_token")

    response = client.post("/api/auth/logout")

    assert response.status_code == 200

    client.cookies.set("session_token", token)

    response = client.get("/api/auth/me")

    assert response.status_code == 401

    client.cookies.clear()


# Authorization and validation

def test_viewer_can_read_orders(viewer):
    response = viewer.get(
        "/api/orders",
        params={"limit": 3},
    )

    assert response.status_code == 200
    assert len(response.json()) == 3


@pytest.mark.parametrize(
    "method,path,payload",
    [
        ("PATCH", "/api/orders/ORD-1001", {"status": "pending"}),
        ("POST", "/api/orders/ORD-1002/sync", None),
    ],
)
def test_viewer_cannot_modify_orders(viewer, method, path, payload):
    response = viewer.request(method, path, json=payload)

    assert response.status_code == 403


@pytest.mark.parametrize("limit", [0, 101])
def test_invalid_order_limit(viewer, limit):
    response = viewer.get(
        "/api/orders",
        params={"limit": limit},
    )

    assert response.status_code == 422


def test_operator_can_update_order(operator):
    number = "ORD-1001"
    original = get_order(operator, number)["status"]

    updated = (
        "processing"
        if original != "processing"
        else "pending"
    )

    try:
        response = operator.patch(
            f"/api/orders/{number}",
            json={"status": updated},
        )

        assert response.status_code == 200
        assert get_order(operator, number)["status"] == updated

    finally:
        restored = operator.patch(
            f"/api/orders/{number}",
            json={"status": original},
        )

        assert restored.status_code == 200


def test_invalid_order_status(operator):
    response = operator.patch(
        "/api/orders/ORD-1001",
        json={"status": "invalid"},
    )

    assert response.status_code == 422


@pytest.mark.parametrize("operation", ["update", "sync"])
def test_nonexistent_order(operator, operation):
    path = "/api/orders/ORD-NOT-FOUND"

    if operation == "update":
        response = operator.patch(
            path,
            json={"status": "pending"},
        )
    else:
        response = operator.post(f"{path}/sync")

    assert response.status_code == 404


def test_successful_fulfillment_sync(operator):
    response = operator.post("/api/orders/ORD-1002/sync")

    assert response.status_code == 200
    assert response.json()["sync_status"] == "synced"
    assert get_order(operator, "ORD-1002")["fulfillment_status"] == "delivered"


# Incident test utilities

def compose(*args, overrides=None):
    environment = os.environ.copy()
    environment.update(overrides or {})

    subprocess.run(
        ["docker", "compose", *args],
        cwd=ROOT,
        env=environment,
        check=True,
        timeout=120,
    )


def wait_for_http(url):
    deadline = time.monotonic() + 45

    while time.monotonic() < deadline:
        try:
            response = httpx.get(
                url,
                timeout=5,
                trust_env=False,
            )

            if response.status_code == 200:
                return

        except httpx.HTTPError:
            pass

        time.sleep(1)

    pytest.fail(f"Service did not recover: {url}")


def recreate_fulfillment(delay):
    compose(
        "up",
        "-d",
        "--force-recreate",
        "--no-deps",
        "fulfillment",
        overrides={
            "FULFILLMENT_DELAY_SECONDS": str(delay),
        },
    )

    wait_for_http("http://127.0.0.1:8001/openapi.json")


# Automated incident simulations

@pytest.mark.incident
@pytest.mark.parametrize(
    "failure,expected_code",
    [
        ("timeout", 504),
        ("outage", 502),
    ],
)
def test_fulfillment_failure(operator, failure, expected_code):
    number = "ORD-1002"
    path = f"/api/orders/{number}/sync"

    baseline = operator.post(path)
    assert baseline.status_code == 200

    previous_status = get_order(
        operator,
        number,
    )["fulfillment_status"]

    try:
        if failure == "timeout":
            recreate_fulfillment(8)
        else:
            compose("stop", "fulfillment")

        response = operator.post(path)

        assert response.status_code == expected_code

        order = get_order(operator, number)

        assert order["sync_status"] == "failed"
        assert order["fulfillment_status"] == previous_status

    finally:
        recreate_fulfillment(0)
        recovery = operator.post(path)

    assert recovery.status_code == 200
    assert recovery.json()["sync_status"] == "synced"


@pytest.mark.incident
def test_database_outage(operator):
    try:
        compose("stop", "db")

        live = operator.get("/health/live")
        ready = operator.get("/health/ready")
        orders = operator.get("/api/orders")

        assert live.status_code == 200
        assert ready.status_code == 503
        assert ready.json()["database"] == "disconnected"
        assert orders.status_code == 503

    finally:
        compose("start", "db")
        wait_for_http(f"{BASE_URL}/health/ready")

    assert operator.get("/api/orders").status_code == 200
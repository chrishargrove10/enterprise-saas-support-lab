import logging
import os

import psycopg
from psycopg.rows import dict_row
from fastapi import FastAPI, HTTPException, Query, Cookie, Depends, Response
from fastapi.responses import FileResponse, JSONResponse
from typing import Literal
from pydantic import BaseModel, SecretStr
import hashlib
import secrets


app = FastAPI(title="OrderFlow API")
logger = logging.getLogger("uvicorn.error")


def get_connection():
    return psycopg.connect(
        host=os.environ["DB_HOST"],
        port=int(os.environ["DB_PORT"]),
        dbname=os.environ["DB_NAME"],
        user=os.environ["DB_USER"],
        password=os.environ["DB_PASSWORD"],
        connect_timeout=3,
        row_factory=dict_row,
    )

class LoginRequest(BaseModel):
    username: str
    password: SecretStr


def hash_token(token: str):
    return hashlib.sha256(token.encode()).hexdigest()


def get_current_user(
    session_token: str | None = Cookie(default=None)
):
    if not session_token:
        raise HTTPException(
            status_code=401,
            detail="Authentication required",
        )

    try:
        with get_connection() as conn:
            user = conn.execute(
                """
                SELECT u.username, u.role
                FROM sessions s
                JOIN app_users u ON s.user_id = u.id
                WHERE s.token_hash = %s
                    AND s.expires_at > NOW()
                    AND u.is_active = TRUE
                """,
                (hash_token(session_token),),
            ).fetchone()

    except psycopg.OperationalError:
        raise HTTPException(
            status_code=503,
            detail="Database unavailable",
        )

    if not user:
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired session",
        )

    return user


def require_operator(user: dict = Depends(get_current_user)):
    if user["role"] != "operator":
        raise HTTPException(
            status_code=403,
            detail="Operator permission required",
        )

    return user


@app.post("/api/auth/login")
def login(request: LoginRequest, response: Response):
    password = request.password.get_secret_value()

    if not password or len(password.encode()) > 72:
        raise HTTPException(
            status_code=401,
            detail="Invalid credentials",
        )

    try:
        with get_connection() as conn:
            user = conn.execute(
                """
                SELECT id, username, role
                FROM app_users
                WHERE username = %s
                    AND is_active = TRUE
                    AND password_hash = crypt(%s, password_hash)
                """,
                (request.username, password),
            ).fetchone()

            if not user:
                raise HTTPException(
                    status_code=401,
                    detail="Invalid credentials",
                )

            token = secrets.token_urlsafe(32)

            conn.execute(
                """
                INSERT INTO sessions (
                    token_hash, user_id, expires_at
                )
                VALUES (
                    %s, %s, NOW() + INTERVAL '30 minutes'
                )
                """,
                (hash_token(token), user["id"]),
            )

    except psycopg.OperationalError:
        raise HTTPException(
            status_code=503,
            detail="Database unavailable",
        )

    response.set_cookie(
        key="session_token",
        value=token,
        httponly=True,
        samesite="strict",
        max_age=1800,
        path="/",
    )

    return {
        "username": user["username"],
        "role": user["role"],
    }


@app.get("/api/auth/me")
def current_user(user: dict = Depends(get_current_user)):
    return user


@app.post("/api/auth/logout")
def logout(
    response: Response,
    session_token: str | None = Cookie(default=None),
):
    if session_token:
        try:
            with get_connection() as conn:
                conn.execute(
                    "DELETE FROM sessions WHERE token_hash = %s",
                    (hash_token(session_token),),
                )

        except psycopg.OperationalError:
            raise HTTPException(
                status_code=503,
                detail="Database unavailable",
            )

    response.delete_cookie("session_token", path="/")

    return {"status": "logged_out"}


@app.get("/health/live")
def liveness():
    return {"status": "healthy"}


@app.get("/health/ready")
def readiness():
    try:
        with get_connection() as conn:
            conn.execute("SELECT 1")

        return {
            "status": "ready",
            "database": "connected",
        }

    except psycopg.Error as exc:
        logger.warning(
            "Database readiness check failed: %s",
            type(exc).__name__,
        )

        return JSONResponse(
            status_code=503,
            content={
                "status": "unavailable",
                "database": "disconnected",
            },
        )


@app.get("/api/orders")
def get_orders(
    limit: int = Query(default=50, ge=1, le=100),
    user: dict = Depends(get_current_user),
):
    try:
        with get_connection() as conn:
            with conn.cursor() as cursor:
                cursor.execute(
                    """
                    SELECT
                        o.order_number,
                        c.name AS customer_name,
                        o.status,
                        o.fulfillment_status,
                        o.sync_status,
                        o.created_at
                    FROM orders o
                    JOIN customers c
                        ON o.customer_id = c.id
                    ORDER BY o.id
                    LIMIT %s
                    """,
                    (limit,),
                )

                return cursor.fetchall()

    except psycopg.OperationalError:
        logger.error("Database connection failed during order retrieval")

        raise HTTPException(
            status_code=503,
            detail="Database unavailable",
        )

    
@app.get("/", include_in_schema=False)
def homepage():
    return FileResponse("static/index.html")


class OrderStatusUpdate(BaseModel):
    status: Literal[
        "pending",
        "processing",
        "fulfilled",
        "cancelled",
    ]


@app.patch("/api/orders/{order_number}")
def update_order(
    order_number: str,
    update: OrderStatusUpdate,
    user: dict = Depends(require_operator),
):
    try:
        with get_connection() as conn:
            with conn.cursor() as cursor:
                cursor.execute(
                    """
                    UPDATE orders
                    SET status = %s
                    WHERE order_number = %s
                    RETURNING order_number, status
                    """,
                    (update.status, order_number),
                )

                result = cursor.fetchone()

                if result is None:
                    raise HTTPException(
                        status_code=404,
                        detail="Order not found",
                    )

                return result

    except psycopg.OperationalError:
        logger.error("Database connection failed during order update")

        raise HTTPException(
            status_code=503,
            detail="Database unavailable",
        )
import logging
import os

import psycopg
from psycopg.rows import dict_row
from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import FileResponse, JSONResponse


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
def get_orders(limit: int = Query(default=50, ge=1, le=100)):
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
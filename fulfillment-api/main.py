import os
import time

from fastapi import FastAPI, HTTPException


app = FastAPI(title="OrderFlow Fulfillment Provider")

statuses = [
    "pending",
    "in_transit",
    "delivered",
    "cancelled",
]

fulfillments = {
    f"FUL-{1000 + i}": statuses[i % 4]
    for i in range(1, 51)
}


@app.get("/health/live")
def liveness():
    return {"status": "healthy"}


@app.get("/api/fulfillments/{fulfillment_ref}")
def get_fulfillment(fulfillment_ref: str):
    delay = float(
        os.getenv("FULFILLMENT_DELAY_SECONDS", "0")
    )

    if delay > 0:
        time.sleep(delay)

    if fulfillment_ref not in fulfillments:
        raise HTTPException(
            status_code=404,
            detail="Fulfillment reference not found",
        )

    return {
        "fulfillment_ref": fulfillment_ref,
        "status": fulfillments[fulfillment_ref],
    }
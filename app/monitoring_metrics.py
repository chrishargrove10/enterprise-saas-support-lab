from time import perf_counter

from fastapi import Request, Response
from prometheus_client import (
    Counter,
    Histogram,
    generate_latest,
    CONTENT_TYPE_LATEST,
)


HTTP_REQUESTS = Counter(
    "orderflow_http_requests_total",
    "Total HTTP requests",
    ["method", "route", "status_code"],
)

HTTP_DURATION = Histogram(
    "orderflow_http_request_duration_seconds",
    "HTTP request duration in seconds",
    ["method", "route"],
)


def install_metrics(app):
    @app.middleware("http")
    async def observe_requests(request: Request, call_next):
        if request.url.path == "/metrics":
            return await call_next(request)

        start = perf_counter()
        status_code = 500

        try:
            response = await call_next(request)
            status_code = response.status_code
            return response

        finally:
            duration = perf_counter() - start

            route = getattr(
                request.scope.get("route"),
                "path",
                "unmatched",
            )

            HTTP_REQUESTS.labels(
                request.method,
                route,
                str(status_code),
            ).inc()

            HTTP_DURATION.labels(
                request.method,
                route,
            ).observe(duration)

    @app.get("/metrics", include_in_schema=False)
    def metrics():
        return Response(
            content=generate_latest(),
            headers={"Content-Type": CONTENT_TYPE_LATEST},
        )
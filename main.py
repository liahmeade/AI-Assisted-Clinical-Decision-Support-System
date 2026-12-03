
import time
import uuid

from fastapi import FastAPI, Request

from routes.auth import router as auth_router
from routes.input import router as input_router
from routes.process import router as process_router
from routes.retrieve import router as retrieve_router
from routes.organizations import router as organizations_router
from routes.patients import router as patients_router

from services.logging_service import log_event, log_http_request


app = FastAPI(
    title="Clinical Decision Support System API",
    description="Backend API for AI-assisted clinical decision support",
    version="1.0.0"
)


@app.middleware("http")
async def request_logging_middleware(request: Request, call_next):
    """Measure and log API request performance."""

    request_id = str(uuid.uuid4())
    request.state.request_id = request_id

    start_time = time.perf_counter()
    status_code = 500

    try:
        response = await call_next(request)
        status_code = response.status_code

        response.headers["X-Request-ID"] = request_id

        return response

    except Exception as exc:
        log_event(
            "http_request_error",
            level=40,
            method=request.method,
            exception_type=type(exc).__name__,
            request_id=request_id
        )
        raise

    finally:
        duration_ms = (time.perf_counter() - start_time) * 1000

        # Use the matched route template rather than the raw URL.
        # This avoids logging patient identifiers in URL paths.
        route = request.scope.get("route")
        endpoint = getattr(route, "path", request.url.path)

        log_http_request(
            method=request.method,
            endpoint=endpoint,
            status_code=status_code,
            duration_ms=duration_ms,
            request_id=request_id
        )

app.include_router(auth_router)
app.include_router(input_router)
app.include_router(process_router)
app.include_router(retrieve_router)
app.include_router(organizations_router)
app.include_router(patients_router)

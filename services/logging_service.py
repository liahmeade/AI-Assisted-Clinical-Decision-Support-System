
import json
import logging
from datetime import datetime, timezone
from pathlib import Path


# Store logs in DSS/logs/application.jsonl
PROJECT_ROOT = Path(__file__).resolve().parent.parent
LOG_DIRECTORY = PROJECT_ROOT / "logs"
LOG_DIRECTORY.mkdir(parents=True, exist_ok=True)

LOG_FILE = LOG_DIRECTORY / "application.jsonl"


class JSONFormatter(logging.Formatter):
    """Format log records as JSON objects, one per line."""

    def format(self, record):
        log_entry = {
            "timestamp": datetime.fromtimestamp(
                record.created, tz=timezone.utc
            ).isoformat(),
            "level": record.levelname,
            "event": getattr(record, "event", "application_event"),
        }

        log_entry.update(getattr(record, "event_data", {}))

        return json.dumps(log_entry, default=str)


# Configure application logger
logger = logging.getLogger("dss")
logger.setLevel(logging.INFO)
logger.propagate = False

# Prevent duplicate handlers when Uvicorn reloads the application
if not logger.handlers:
    formatter = JSONFormatter()

    file_handler = logging.FileHandler(
        LOG_FILE,
        encoding="utf-8"
    )
    file_handler.setFormatter(formatter)

    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)

    logger.addHandler(file_handler)
    logger.addHandler(console_handler)

def log_event(event: str, level=logging.INFO, **fields):
    """Record a structured application event."""

    logger.log(
        level,
        event,
        extra={
            "event": event,
            "event_data": fields
        }
    )

def log_http_request(
    method: str,
    endpoint: str,
    status_code: int,
    duration_ms: float,
    request_id: str
):
    """Record HTTP request information."""

    log_event(
        "http_request",
        method=method,
        endpoint=endpoint,
        status_code=status_code,
        duration_ms=round(duration_ms, 2),
        request_id=request_id
    )

def log_ai_processing(
    request_id: int,
    input_id: int,
    status: str,
    latency_ms: float
):
    """Record AI processing information."""

    log_event(
        "ai_processing",
        request_id=request_id,
        input_id=input_id,
        status=status,
        latency_ms=round(latency_ms, 2)
    )

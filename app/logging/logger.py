"""Structured JSON console logger."""

import json
import logging
import sys
from datetime import datetime
from typing import Any

from app.config import settings


class StructuredFormatter(logging.Formatter):
    """Custom formatter for structured JSON logging."""

    def format(self, record: logging.LogRecord) -> str:
        """Format log record as JSON."""
        log_data = {
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }

        # Add extra fields if present
        if hasattr(record, "run_id"):
            log_data["run_id"] = record.run_id
        if hasattr(record, "trace_id"):
            log_data["trace_id"] = record.trace_id
        if hasattr(record, "user_id"):
            log_data["user_id"] = record.user_id
        if hasattr(record, "stage_name"):
            log_data["stage_name"] = record.stage_name
        if hasattr(record, "event_type"):
            log_data["event_type"] = record.event_type

        # Add exception info if present
        if record.exc_info:
            log_data["exception"] = self.formatException(record.exc_info)

        return json.dumps(log_data)


def get_logger(name: str) -> logging.Logger:
    """Get a structured logger instance.

    Args:
        name: Logger name (typically __name__)

    Returns:
        Configured logger instance
    """
    logger = logging.getLogger(name)

    # Only configure if not already configured
    if not logger.handlers:
        logger.setLevel(getattr(logging, settings.log_level.upper(), logging.INFO))

        # Console handler with structured formatter
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setFormatter(StructuredFormatter())
        logger.addHandler(console_handler)

        # Don't propagate to root logger
        logger.propagate = False

    return logger


def log_stage_event(
    logger: logging.Logger,
    event_type: str,
    run_id: str,
    stage_name: str,
    trace_id: str | None = None,
    payload: dict[str, Any] | None = None,
) -> None:
    """Log a stage event with structured context.

    Args:
        logger: Logger instance
        event_type: Type of event
        run_id: Processing run identifier
        stage_name: Stage name
        trace_id: Optional trace identifier
        payload: Optional event payload
    """
    extra = {
        "run_id": run_id,
        "stage_name": stage_name,
        "event_type": event_type,
    }
    if trace_id:
        extra["trace_id"] = trace_id

    message = f"Stage event: {event_type} - {stage_name}"
    if payload:
        message += f" - {json.dumps(payload)}"

    logger.info(message, extra=extra)


def log_access_event(
    logger: logging.Logger,
    event_type: str,
    user_id: str,
    run_id: str | None = None,
    trace_id: str | None = None,
    payload: dict[str, Any] | None = None,
) -> None:
    """Log an access event with structured context.

    Args:
        logger: Logger instance
        event_type: Type of event
        user_id: User identifier
        run_id: Optional processing run identifier
        trace_id: Optional trace identifier
        payload: Optional event payload
    """
    extra = {
        "user_id": user_id,
        "event_type": event_type,
    }
    if run_id:
        extra["run_id"] = run_id
    if trace_id:
        extra["trace_id"] = trace_id

    message = f"Access event: {event_type} by user {user_id}"
    if payload:
        message += f" - {json.dumps(payload)}"

    logger.info(message, extra=extra)


def log_processing_event(
    logger: logging.Logger,
    event_type: str,
    run_id: str,
    trace_id: str,
    payload: dict[str, Any] | None = None,
) -> None:
    """Log a record processing event with structured context.

    Args:
        logger: Logger instance
        event_type: Type of event
        run_id: Processing run identifier
        trace_id: Trace identifier
        payload: Optional event payload
    """
    extra = {
        "run_id": run_id,
        "trace_id": trace_id,
        "event_type": event_type,
    }

    message = f"Processing event: {event_type} for trace {trace_id}"
    if payload:
        message += f" - {json.dumps(payload)}"

    logger.info(message, extra=extra)

import hashlib
import logging
import os

import structlog

SENSITIVE_KEYS = {"query", "answer", "draft", "email", "phone", "name"}


def hash_id(value: str | None) -> str:
    if not value:
        return "none"
    return hashlib.sha256(value.encode("utf-8")).hexdigest()[:12]


def _redact(_logger, _method, event_dict):
    for key in list(event_dict):
        if key in SENSITIVE_KEYS:
            value = event_dict[key]
            event_dict[key] = f"<redacted:{len(str(value))}>"
    return event_dict


def configure_logging() -> None:
    level_name = os.getenv("LOG_LEVEL", "INFO").upper()
    level = getattr(logging, level_name, logging.INFO)
    logging.basicConfig(level=level, format="%(message)s")
    structlog.configure(
        processors=[
            structlog.contextvars.merge_contextvars,
            _redact,
            structlog.processors.add_log_level,
            structlog.processors.TimeStamper(fmt="iso", utc=True),
            structlog.processors.JSONRenderer(),
        ],
        wrapper_class=structlog.make_filtering_bound_logger(level),
        cache_logger_on_first_use=True,
    )


def get_logger(name: str = "copilot"):
    if not structlog.is_configured():
        configure_logging()
    return structlog.get_logger(name)

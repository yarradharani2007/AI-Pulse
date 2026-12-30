"""Emit controlled event names, never request or exception payloads."""

import json
import logging
from datetime import UTC, datetime


class JsonFormatter(logging.Formatter):
    def __init__(self, environment):
        super().__init__()
        self.environment = environment

    def format(self, record):
        data = {
            "timestamp": datetime.fromtimestamp(record.created, UTC).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "environment": self.environment,
            "event": record.msg if record.msg in EVENTS else "application_event",
        }
        if record.exc_info:
            data["error_type"] = record.exc_info[0].__name__
        return json.dumps(data)


EVENTS = ("startup", "shutdown", "source_failed", "request_failed", "model_failed")
log = logging.getLogger("app")


def configure(settings):
    handler = logging.StreamHandler()
    handler.setFormatter(JsonFormatter(settings.app_env))
    log.handlers[:] = [handler]
    log.setLevel(settings.log_level)
    log.propagate = False

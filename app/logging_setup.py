"""Структуровані JSON-логи: один рядок = один запис з рівнем INFO/ERROR."""
import json
import logging
import sys
from datetime import datetime, timezone


class JsonFormatter(logging.Formatter):
    def format(self, record):
        entry = {
            "time": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "level": record.levelname,
            "logger": record.name,
            "msg": record.getMessage(),
        }
        entry.update(getattr(record, "extra_fields", {}))
        if record.exc_info:  # коротко: тип і текст помилки (повний traceback засмічує лог)
            exc_type, exc, _ = record.exc_info
            entry["error"] = f"{exc_type.__name__}: {exc}"
        return json.dumps(entry, ensure_ascii=False)


def setup_logging(level=logging.INFO):
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(JsonFormatter())
    root = logging.getLogger()
    root.handlers[:] = [handler]
    root.setLevel(level)
    logging.getLogger("werkzeug").setLevel(logging.WARNING)

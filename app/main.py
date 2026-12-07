"""Notes API — простий сервіс нотаток для фінального проєкту з DevOps."""
import logging
import os
import time

from flask import Flask, g, jsonify, request

from app.logging_setup import setup_logging

setup_logging()
log = logging.getLogger("notes")

APP_VERSION = os.getenv("APP_VERSION", "dev")
app = Flask(__name__)
NOTES: list[dict] = []


def _log(level, msg, **fields):
    log.log(level, msg, extra={"extra_fields": fields})


@app.before_request
def _start_timer():
    g.start = time.perf_counter()


@app.after_request
def _access_log(resp):
    ms = round((time.perf_counter() - g.start) * 1000, 2)
    level = logging.ERROR if resp.status_code >= 500 else logging.INFO
    _log(level, "request", method=request.method, path=request.path, status=resp.status_code, duration_ms=ms)
    return resp


@app.get("/")
def index():
    return jsonify(service="notes-api", version=APP_VERSION, notes=len(NOTES))


@app.get("/health")
def health():
    return jsonify(status="ok")


@app.get("/api/notes")
def list_notes():
    return jsonify(NOTES)


@app.post("/api/notes")
def add_note():
    data = request.get_json(silent=True) or {}
    text = str(data.get("text", "")).strip()
    if not text:
        _log(logging.WARNING, "validation failed", reason="empty text")
        return jsonify(error="field 'text' is required"), 400
    note = {"id": len(NOTES) + 1, "text": text}
    NOTES.append(note)
    _log(logging.INFO, "note created", note_id=note["id"])
    return jsonify(note), 201


@app.get("/api/crash")
def crash():
    """Навмисна помилка — щоб продемонструвати запис рівня ERROR у логах."""
    raise RuntimeError("demo failure")


@app.errorhandler(Exception)
def handle_error(exc):
    log.error("unhandled exception", exc_info=exc, extra={"extra_fields": {"path": request.path}})
    return jsonify(error="internal server error"), 500

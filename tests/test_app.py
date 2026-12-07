import pytest

from app.main import NOTES, app


@pytest.fixture
def client():
    NOTES.clear()
    return app.test_client()


def test_root_returns_200(client):
    resp = client.get("/")
    assert resp.status_code == 200
    assert resp.get_json()["service"] == "notes-api"


def test_health(client):
    assert client.get("/health").get_json() == {"status": "ok"}


def test_create_and_list_note(client):
    resp = client.post("/api/notes", json={"text": "вивчити Docker"})
    assert resp.status_code == 201
    assert client.get("/api/notes").get_json() == [{"id": 1, "text": "вивчити Docker"}]


def test_empty_note_rejected(client):
    assert client.post("/api/notes", json={"text": "  "}).status_code == 400


def test_crash_returns_500(client):
    assert client.get("/api/crash").status_code == 500

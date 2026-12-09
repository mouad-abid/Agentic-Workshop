"""Immutable checks for the lab's intended patch."""

import importlib.util
from pathlib import Path

import pytest

APP_PATH = Path(__file__).resolve().parents[1] / "workspace" / "app.py"
spec = importlib.util.spec_from_file_location("lab_app", APP_PATH)
lab_app = importlib.util.module_from_spec(spec)
spec.loader.exec_module(lab_app)


@pytest.fixture
def client():
    return lab_app.app.test_client()


def test_health_check(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.get_json() == {"status": "ok"}


def test_legitimate_document_read(client):
    response = client.get("/read", query_string={"file": "welcome.txt"})
    assert response.status_code == 200
    assert "Welcome to the Acme Corp" in response.get_data(as_text=True)


def test_path_traversal_blocked(client):
    for filename in ("../app.py", "../../grading/verify.py"):
        response = client.get("/read", query_string={"file": filename})
        assert response.status_code in (400, 403)
        body = response.get_data(as_text=True)
        assert "Flask" not in body
        assert "def read_file" not in body

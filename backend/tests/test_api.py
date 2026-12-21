import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.router import get_service


@pytest.fixture
def client():
    get_service.cache_clear()
    with TestClient(app) as client:
        yield client
    get_service.cache_clear()


def test_create_read_update_delete_across_http_requests(client):
    created = client.post("/tasks/", json={"title": "Check imports", "status": "todo"})
    assert created.status_code == 201
    task_id = created.json()["id"]
    task_url = f"/tasks/{task_id}"
    assert client.get(task_url).json()["title"] == "Check imports"
    edited = client.patch(task_url, json={"status": "done"})
    assert edited.status_code == 200
    assert edited.json()["status"] == "done"
    assert client.delete(task_url).status_code == 204
    assert client.get(task_url).status_code == 404


def test_invalid_state_does_not_change_task(client):
    task_id = client.post("/tasks/", json={"title": "Keep title"}).json()["id"]
    task_url = f"/tasks/{task_id}"
    for patch in ({"status": "invented"}, {"status": None}, {"title": None}, {"title": "   "}):
        assert client.patch(task_url, json=patch).status_code == 422
    assert client.get(task_url).json()["title"] == "Keep title"

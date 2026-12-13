"""
Unit tests covering domain logic, service, and API endpoints.
100% of core logic must pass before any commit.
"""
from uuid import UUID, uuid4
import pytest
from fastapi.testclient import TestClient

from app.models import Task, TaskCreate, TaskStatus, Priority, TaskTitle
from app.service import TaskService, TaskRepository
from app.main import app, get_task_service


@pytest.fixture
def repository() -> TaskRepository:
    return TaskRepository()


@pytest.fixture
def service(repository: TaskRepository) -> TaskService:
    return TaskService(repository)


@pytest.fixture
def client() -> TestClient:
    # Shared repository for the test client lifetime
    shared_repo = TaskRepository()
    def override_service() -> TaskService:
        return TaskService(shared_repo)
    app.dependency_overrides[get_task_service] = override_service
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


class TestValueObjects:
    def test_task_title_valid(self) -> None:
        title = TaskTitle(value="  Valid Title  ")
        assert title.value == "Valid Title"

    def test_task_title_too_short(self) -> None:
        with pytest.raises(ValueError):
            TaskTitle(value="ab")

    def test_task_title_empty_after_strip(self) -> None:
        with pytest.raises(ValueError):
            TaskTitle(value="   ")


class TestTaskService:
    def test_create_task(self, service: TaskService) -> None:
        data = TaskCreate(title="Implement senior architecture", priority=Priority.HIGH)
        task = service.create_task(data)
        assert isinstance(task.id.value, UUID)
        assert task.title.value == "Implement senior architecture"
        assert task.status == TaskStatus.TODO
        assert task.priority == Priority.HIGH

    def test_list_and_filter(self, service: TaskService) -> None:
        service.create_task(TaskCreate(title="Task A"))
        service.create_task(TaskCreate(title="Task B"))
        service.update_status(
            service.list_tasks()[0].id.value,
            TaskStatus.DONE,
        )
        all_tasks = service.list_tasks()
        done_tasks = service.list_tasks(status=TaskStatus.DONE)
        assert len(all_tasks) == 2
        assert len(done_tasks) == 1

    def test_update_status_not_found(self, service: TaskService) -> None:
        result = service.update_status(uuid4(), TaskStatus.DONE)
        assert result is None


class TestAPI:
    def test_create_and_get(self, client: TestClient) -> None:
        response = client.post("/tasks", json={
            "title": "Write unit tests",
            "description": "Cover all business rules",
            "priority": "high",
        })
        assert response.status_code == 201
        data = response.json()
        assert data["title"] == "Write unit tests"
        assert data["status"] == "todo"
        task_id = data["id"]

        get_resp = client.get(f"/tasks/{task_id}")
        assert get_resp.status_code == 200
        assert get_resp.json()["id"] == task_id

    def test_invalid_title_rejected(self, client: TestClient) -> None:
        response = client.post("/tasks", json={"title": "ab"})
        assert response.status_code == 422

    def test_unknown_field_rejected(self, client: TestClient) -> None:
        response = client.post("/tasks", json={
            "title": "Valid title",
            "unknown_field": "should fail",
        })
        assert response.status_code == 422

    def test_list_tasks(self, client: TestClient) -> None:
        client.post("/tasks", json={"title": "First task"})
        client.post("/tasks", json={"title": "Second task"})
        response = client.get("/tasks")
        assert response.status_code == 200
        assert len(response.json()) == 2

    def test_update_status(self, client: TestClient) -> None:
        create = client.post("/tasks", json={"title": "Status change test"})
        task_id = create.json()["id"]
        response = client.patch(f"/tasks/{task_id}/status", json={"status": "done"})
        assert response.status_code == 200
        assert response.json()["status"] == "done"

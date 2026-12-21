import pytest
from fastapi.testclient import TestClient

from app.main import app


def test_plan_respects_priority_dependencies_and_return_reserve():
    request = {
        "budget_minutes": 30,
        "reserve_minutes": 10,
        "tasks": [
            {"id": "review", "minutes": 5, "priority": 90, "depends_on": ["build"]},
            {"id": "long-build", "minutes": 25, "priority": 100},
            {"id": "build", "minutes": 12, "priority": 10},
            {"id": "report", "minutes": 5, "depends_on": ["long-build"]},
        ],
    }
    with TestClient(app) as client:
        response = client.post("/mission/plan", json=request)
        assert response.status_code == 200
        assert response.json() == {
            "ordered_steps": ["build", "review"],
            "allocated_minutes": 17,
            "unallocated_minutes": 3,
            "reserve_minutes": 10,
            "root_budget_blockers": [
                {"id": "long-build", "minimum_extra_minutes": 22, "blocked_tasks": ["report"]},
            ],
            "deferred": [
                {"id": "long-build", "reason": "budget", "waiting_for": []},
                {"id": "report", "reason": "dependency", "waiting_for": ["long-build"]},
            ],
        }
        assert client.get("/tasks/").json() == []


@pytest.mark.parametrize(
    "tasks",
    [
        [{"id": "a", "minutes": 2, "depends_on": ["missing"]}],
        [{"id": "a", "minutes": 2, "depends_on": ["a"]}],
        [{"id": "a", "minutes": 2, "depends_on": ["b"]}, {"id": "b", "minutes": 3, "depends_on": ["a"]}],
        [{"id": "a", "minutes": 2}, {"id": "a", "minutes": 1}],
        [{"id": "a", "minutes": True}],
    ],
)
def test_invalid_plan_is_rejected(tasks):
    with TestClient(app) as client:
        assert client.post("/mission/plan", json={
            "budget_minutes": 20, "reserve_minutes": 5, "tasks": tasks,
        }).status_code == 422


def test_full_reserve_causes_hold_and_an_excess_reserve_is_invalid():
    with TestClient(app) as client:
        payload = {"budget_minutes": 10, "reserve_minutes": 10, "tasks": [{"id": "a", "minutes": 1}]}
        result = client.post("/mission/plan", json=payload).json()
        assert result["ordered_steps"] == []
        assert result["reserve_minutes"] == 10
        assert result["deferred"][0]["reason"] == "budget"
        payload["reserve_minutes"] = 11
        assert client.post("/mission/plan", json=payload).status_code == 422


def test_equal_priority_uses_stable_id_order():
    with TestClient(app) as client:
        response = client.post("/mission/plan", json={
            "budget_minutes": 4,
            "reserve_minutes": 0,
            "tasks": [{"id": "z", "minutes": 2}, {"id": "a", "minutes": 2}],
        })
        assert response.json()["ordered_steps"] == ["a", "z"]


def test_root_blockers_find_shared_dependencies_without_counting_a_task_twice():
    request = {
        "budget_minutes": 5,
        "reserve_minutes": 2,
        "tasks": [
            {"id": "handoff", "minutes": 1, "depends_on": ["review", "inventory", "contact"]},
            {"id": "review", "minutes": 1, "depends_on": ["access"]},
            {"id": "inventory", "minutes": 1, "depends_on": ["access"]},
            {"id": "contact", "minutes": 5},
            {"id": "access", "minutes": 7},
        ],
    }
    with TestClient(app) as client:
        response = client.post("/mission/plan", json=request)
        assert response.status_code == 200
        assert response.json()["root_budget_blockers"] == [
            {"id": "access", "minimum_extra_minutes": 4, "blocked_tasks": ["handoff", "inventory", "review"]},
            {"id": "contact", "minimum_extra_minutes": 2, "blocked_tasks": ["handoff"]},
        ]
        request["tasks"].reverse()
        assert client.post("/mission/plan", json=request).json() == response.json()


def test_no_root_blockers_when_all_tasks_fit_or_no_tasks_exist():
    with TestClient(app) as client:
        for tasks in [[], [{"id": "ready", "minutes": 3}]]:
            response = client.post("/mission/plan", json={
                "budget_minutes": 5, "reserve_minutes": 2, "tasks": tasks,
            })
            assert response.status_code == 200
            assert response.json()["root_budget_blockers"] == []

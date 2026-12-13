"""
FastAPI application exposing the Task brick.
Strict dependency injection and typed responses.
"""
from typing import List, Optional
from uuid import UUID

from fastapi import FastAPI, HTTPException, Depends, status
from pydantic import BaseModel

from app.models import TaskCreate, TaskResponse, TaskStatus, Priority
from app.service import TaskService, TaskRepository

app = FastAPI(
    title="Senior Task Brick",
    description="Isolated functional brick with strict typing and sealed models",
    version="1.0.0",
)

# Singleton repository for demo (in production: request-scoped or DI container)
_repository = TaskRepository()


def get_task_service() -> TaskService:
    return TaskService(_repository)


class StatusUpdate(BaseModel):
    status: TaskStatus


class PriorityUpdate(BaseModel):
    priority: Priority


@app.post(
    "/tasks",
    response_model=TaskResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new task",
)
def create_task(
    payload: TaskCreate,
    service: TaskService = Depends(get_task_service),
) -> TaskResponse:
    task = service.create_task(payload)
    return TaskResponse(
        id=task.id.value,
        title=task.title.value,
        description=task.description,
        status=task.status,
        priority=task.priority,
        created_at=task.created_at,
        updated_at=task.updated_at,
        assignee_id=task.assignee_id,
    )


@app.get(
    "/tasks",
    response_model=List[TaskResponse],
    summary="List tasks with optional status filter",
)
def list_tasks(
    status_filter: Optional[TaskStatus] = None,
    service: TaskService = Depends(get_task_service),
) -> List[TaskResponse]:
    tasks = service.list_tasks(status=status_filter)
    return [
        TaskResponse(
            id=t.id.value,
            title=t.title.value,
            description=t.description,
            status=t.status,
            priority=t.priority,
            created_at=t.created_at,
            updated_at=t.updated_at,
            assignee_id=t.assignee_id,
        )
        for t in tasks
    ]


@app.get(
    "/tasks/{task_id}",
    response_model=TaskResponse,
    summary="Get a task by ID",
)
def get_task(
    task_id: UUID,
    service: TaskService = Depends(get_task_service),
) -> TaskResponse:
    task = service.get_task(task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return TaskResponse(
        id=task.id.value,
        title=task.title.value,
        description=task.description,
        status=task.status,
        priority=task.priority,
        created_at=task.created_at,
        updated_at=task.updated_at,
        assignee_id=task.assignee_id,
    )


@app.patch(
    "/tasks/{task_id}/status",
    response_model=TaskResponse,
    summary="Update task status",
)
def update_status(
    task_id: UUID,
    payload: StatusUpdate,
    service: TaskService = Depends(get_task_service),
) -> TaskResponse:
    updated = service.update_status(task_id, payload.status)
    if not updated:
        raise HTTPException(status_code=404, detail="Task not found")
    return TaskResponse(
        id=updated.id.value,
        title=updated.title.value,
        description=updated.description,
        status=updated.status,
        priority=updated.priority,
        created_at=updated.created_at,
        updated_at=updated.updated_at,
        assignee_id=updated.assignee_id,
    )


@app.patch(
    "/tasks/{task_id}/priority",
    response_model=TaskResponse,
)
def update_priority(
    task_id: UUID,
    payload: PriorityUpdate,
    service: TaskService = Depends(get_task_service),
) -> TaskResponse:
    updated = service.update_priority(task_id, payload.priority)
    if not updated:
        raise HTTPException(status_code=404, detail="Task not found")
    return TaskResponse(
        id=updated.id.value,
        title=updated.title.value,
        description=updated.description,
        status=updated.status,
        priority=updated.priority,
        created_at=updated.created_at,
        updated_at=updated.updated_at,
        assignee_id=updated.assignee_id,
    )

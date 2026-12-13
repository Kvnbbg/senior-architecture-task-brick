"""
Task service layer - business logic isolated from API and persistence.
"""
from typing import Dict, List, Optional
from uuid import UUID

from app.models import Task, TaskCreate, TaskStatus, Priority, TaskId, TaskTitle


class TaskRepository:
    """In-memory repository for demonstration. In production, use SQLAlchemy/Postgres."""
    def __init__(self) -> None:
        self._store: Dict[UUID, Task] = {}

    def save(self, task: Task) -> Task:
        self._store[task.id.value] = task
        return task

    def get(self, task_id: UUID) -> Optional[Task]:
        return self._store.get(task_id)

    def list_all(self) -> List[Task]:
        return list(self._store.values())

    def delete(self, task_id: UUID) -> bool:
        if task_id in self._store:
            del self._store[task_id]
            return True
        return False


class TaskService:
    """Domain service with pure business logic."""
    def __init__(self, repository: TaskRepository) -> None:
        self._repository = repository

    def create_task(self, data: TaskCreate) -> Task:
        title = TaskTitle(value=data.title)
        task = Task(
            title=title,
            description=data.description,
            priority=data.priority,
            assignee_id=data.assignee_id,
        )
        return self._repository.save(task)

    def get_task(self, task_id: UUID) -> Optional[Task]:
        return self._repository.get(task_id)

    def list_tasks(self, status: Optional[TaskStatus] = None) -> List[Task]:
        tasks = self._repository.list_all()
        if status:
            return [t for t in tasks if t.status == status]
        return tasks

    def update_status(self, task_id: UUID, new_status: TaskStatus) -> Optional[Task]:
        task = self._repository.get(task_id)
        if not task:
            return None
        updated = task.with_status(new_status)
        return self._repository.save(updated)

    def update_priority(self, task_id: UUID, new_priority: Priority) -> Optional[Task]:
        task = self._repository.get(task_id)
        if not task:
            return None
        updated = task.with_priority(new_priority)
        return self._repository.save(updated)

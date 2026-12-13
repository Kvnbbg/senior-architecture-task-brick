"""
Domain models for Task management.
Strict typing with Pydantic v2, value objects, and sealed models.
"""
from datetime import datetime
from enum import Enum
from typing import Annotated, Optional
from uuid import UUID, uuid4

from pydantic import BaseModel, Field, field_validator, ConfigDict


class TaskStatus(str, Enum):
    TODO = "todo"
    IN_PROGRESS = "in_progress"
    DONE = "done"
    CANCELLED = "cancelled"


class Priority(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class TaskId(BaseModel):
    """Value object for Task identifier."""
    value: UUID = Field(default_factory=uuid4)

    model_config = ConfigDict(frozen=True)

    def __str__(self) -> str:
        return str(self.value)


class TaskTitle(BaseModel):
    """Value object enforcing title constraints."""
    value: Annotated[str, Field(min_length=3, max_length=200)]

    model_config = ConfigDict(frozen=True)

    @field_validator("value")
    @classmethod
    def strip_and_validate(cls, v: str) -> str:
        stripped = v.strip()
        if not stripped:
            raise ValueError("Title cannot be empty or whitespace")
        return stripped


class Task(BaseModel):
    """Core domain entity - immutable after creation for safety."""
    id: TaskId = Field(default_factory=TaskId)
    title: TaskTitle
    description: Optional[str] = Field(None, max_length=2000)
    status: TaskStatus = TaskStatus.TODO
    priority: Priority = Priority.MEDIUM
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    assignee_id: Optional[UUID] = None

    model_config = ConfigDict(
        frozen=True,
        from_attributes=True,
        extra="forbid",  # Sealed: reject unknown fields
    )

    def with_status(self, new_status: TaskStatus) -> "Task":
        """Return a new Task with updated status (immutability)."""
        return self.model_copy(update={
            "status": new_status,
            "updated_at": datetime.utcnow(),
        })

    def with_priority(self, new_priority: Priority) -> "Task":
        return self.model_copy(update={
            "priority": new_priority,
            "updated_at": datetime.utcnow(),
        })


class TaskCreate(BaseModel):
    """Input DTO for task creation - sealed and validated."""
    title: str = Field(..., min_length=3, max_length=200)
    description: Optional[str] = Field(None, max_length=2000)
    priority: Priority = Priority.MEDIUM
    assignee_id: Optional[UUID] = None

    model_config = ConfigDict(extra="forbid")


class TaskResponse(BaseModel):
    """Output DTO - only expose what's needed."""
    id: UUID
    title: str
    description: Optional[str]
    status: TaskStatus
    priority: Priority
    created_at: datetime
    updated_at: datetime
    assignee_id: Optional[UUID]

    model_config = ConfigDict(from_attributes=True)

"""Plan a software work session without executing work or spending resources."""

from graphlib import CycleError, TopologicalSorter
from typing import Annotated, Literal

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, ConfigDict, Field

TaskId = Annotated[str, Field(pattern=r"^[a-zA-Z0-9][a-zA-Z0-9_-]{0,47}$")]
Minutes = Annotated[int, Field(ge=0, le=1440)]


class InputModel(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)


class WorkUnit(InputModel):
    id: TaskId
    minutes: Annotated[int, Field(gt=0, le=1440)]
    priority: Annotated[int, Field(ge=0, le=100)] = 0
    depends_on: Annotated[list[TaskId], Field(max_length=32)] = Field(default_factory=list)


class MissionRequest(InputModel):
    budget_minutes: Minutes
    reserve_minutes: Minutes
    tasks: Annotated[list[WorkUnit], Field(max_length=64)]


class DeferredUnit(BaseModel):
    id: str
    reason: Literal["budget", "dependency"]
    waiting_for: list[str] = Field(default_factory=list)


class MissionPlan(BaseModel):
    ordered_steps: list[str]
    allocated_minutes: int
    unallocated_minutes: int
    reserve_minutes: int
    deferred: list[DeferredUnit]


def build_plan(request: MissionRequest) -> MissionPlan:
    """A stable priority-first plan, not an optimal scheduling solver."""
    if request.reserve_minutes > request.budget_minutes:
        raise ValueError("Reserve exceeds the total budget.")

    by_id = {task.id: task for task in request.tasks}
    if len(by_id) != len(request.tasks):
        raise ValueError("Task IDs must be unique.")
    graph = {task.id: set(task.depends_on) for task in request.tasks}
    if any(not dependencies <= by_id.keys() for dependencies in graph.values()):
        raise ValueError("Every dependency must refer to a task in the request.")
    try:
        tuple(TopologicalSorter(graph).static_order())
    except CycleError as error:
        raise ValueError("Task dependencies contain a cycle.") from error

    remaining = request.budget_minutes - request.reserve_minutes
    pending = sorted(request.tasks, key=lambda task: (-task.priority, task.id))
    selected = set()
    order = []
    while pending:
        slot = next(
            (
                index for index, task in enumerate(pending)
                if graph[task.id] <= selected and task.minutes <= remaining
            ),
            None,
        )
        if slot is None:
            break
        task = pending.pop(slot)
        order.append(task.id)
        selected.add(task.id)
        remaining -= task.minutes

    deferred = []
    for task in pending:
        waiting = sorted(graph[task.id] - selected)
        deferred.append(DeferredUnit(
            id=task.id,
            reason="dependency" if waiting else "budget",
            waiting_for=waiting,
        ))
    return MissionPlan(
        ordered_steps=order,
        allocated_minutes=request.budget_minutes - request.reserve_minutes - remaining,
        unallocated_minutes=remaining,
        reserve_minutes=request.reserve_minutes,
        deferred=deferred,
    )


mission_router = APIRouter(prefix="/mission", tags=["mission"])


@mission_router.post("/plan", response_model=MissionPlan)
def plan_work_session(request: MissionRequest) -> MissionPlan:
    try:
        return build_plan(request)
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error)) from error

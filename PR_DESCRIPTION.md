## Pull Request: Introduce Senior Task Brick (Architecture & Typing)

### Context
This PR introduces an isolated functional brick for Task management, built to replace disposable "vibe coding" with senior architectural standards. The goal is a reusable, strictly typed, fully tested domain component that can be safely composed into larger systems.

### Technical Choices
1. **Value Objects** (`TaskId`, `TaskTitle`): Encapsulate invariants (UUID generation, title length + strip).
2. **Sealed Models**: `extra="forbid"` on all DTOs prevents silent data leakage or injection of unknown fields.
3. **Immutable Entities**: `frozen=True` + `model_copy` for status/priority updates — no accidental side effects.
4. **Service Layer**: Pure business logic isolated from FastAPI and persistence.
5. **Dependency Injection**: `get_task_service` enables clean test overrides.
6. **Frontend Alignment**: TypeScript interfaces mirror backend contracts exactly.
7. **In-memory Repository**: Demo only — production would swap for SQLAlchemy/Postgres without touching domain.

### Test Evidence
```
======================== 11 passed, 2 warnings in 2.42s ========================
tests/test_task_brick.py::TestValueObjects::test_task_title_valid PASSED
tests/test_task_brick.py::TestValueObjects::test_task_title_too_short PASSED
tests/test_task_brick.py::TestValueObjects::test_task_title_empty_after_strip PASSED
tests/test_task_brick.py::TestTaskService::test_create_task PASSED
tests/test_task_brick.py::TestTaskService::test_list_and_filter PASSED
tests/test_task_brick.py::TestTaskService::test_update_status_not_found PASSED
tests/test_task_brick.py::TestAPI::test_create_and_get PASSED
tests/test_task_brick.py::TestAPI::test_invalid_title_rejected PASSED
tests/test_task_brick.py::TestAPI::test_unknown_field_rejected PASSED
tests/test_task_brick.py::TestAPI::test_list_tasks PASSED
tests/test_task_brick.py::TestAPI::test_update_status PASSED
```

All core logic is covered. No commit until 100% green.

### Next Steps
- Swap repository for Postgres + SQLAlchemy
- Add React Query / TanStack for frontend data fetching
- Extract into shared package for monorepo
- Add property-based tests (Hypothesis) for value objects

### Review Notes
- Value objects force validation at the boundary.
- Immutability makes concurrent updates safer.
- Unknown fields are rejected — protects against client drift.

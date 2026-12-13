# Senior Task Brick

Isolated functional brick demonstrating senior architectural rigor over disposable "vibe coding".

## Architecture Choices

- **Domain-Driven Design**: Value objects (`TaskId`, `TaskTitle`), sealed entities, immutable updates via `model_copy`.
- **Strict typing**: Pydantic v2 with `extra="forbid"`, Enums, Annotated fields, no `Any`.
- **Separation of concerns**: Models / Service / API (ports & adapters style).
- **Dependency Injection**: FastAPI `Depends` for testability.
- **Immutability**: Frozen models prevent accidental mutation.
- **Frontend contract**: Shared TypeScript interfaces mirroring backend DTOs.

## Running Tests

```bash
cd backend
PYTHONPATH=. pytest tests/ -v
# Expected: 11 passed
```

## Why This Beats Vibe Coding

| Aspect              | Vibe Coding                     | Senior Brick                          |
|---------------------|---------------------------------|---------------------------------------|
| Types               | `any` / loose interfaces        | Sealed models + value objects         |
| Validation          | Runtime surprises               | Pydantic + field validators           |
| Mutability          | In-place mutation               | Immutable entities + copy             |
| Testing             | Optional / happy path only      | Domain + service + API, 100% pass     |
| Unknown fields      | Silently ignored                | Explicitly rejected (`extra=forbid`)  |
| Documentation       | Inline comments                 | Explicit ADRs in PR                   |

This brick is ready for extraction into a larger system or monorepo.

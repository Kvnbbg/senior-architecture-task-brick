# Task Brick: a tested FastAPI and React example

[Project map](PROJECT_MAP.md): entry points, change boundaries, interactions and checks.

## First contribution

[Start with the HTTP status-filter test](https://github.com/Kvnbbg/senior-architecture-task-brick/issues/2). It uses the existing in-memory test fixture. No database or new dependency is required. [How these projects review contributions](https://github.com/Kvnbbg/kvnbbg/blob/main/CONTRIBUTING.md).

A small task API with a typed React task list. Use it to review request validation, separate HTTP handling from business logic, or try a small change without setting up a database.

| If you want to… | Start here |
| --- | --- |
| Try the API | Start FastAPI below, open Swagger, then create, read, update and delete a task. |
| Review the design | Read [the router](backend/app/router.py), [the domain service](backend/app/service.py) and [the HTTP tests](backend/tests/test_api.py). |
| Reuse the UI | See [TaskList](frontend/src/components/TaskList.tsx) and [its render tests](frontend/tests/task-list.test.cjs). |

## Verification record

[PR #1](https://github.com/Kvnbbg/senior-architecture-task-brick/pull/1) records 8 passing Python tests and 3 React render tests at the change that fixed the API demo. Re-run the commands below for your own checkout; the record is not a claim of continuous coverage or browser end-to-end testing.

## Try the API

With Python 3.12:

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pytest
python -m uvicorn app.main:app
```

Open [the local API docs](http://127.0.0.1:8000/docs). The demo keeps tasks in process memory, so they disappear on restart. It has no production database, authentication, deployment or multi-worker persistence.

## Plan a work session with a return reserve

Open the local API docs and use `POST /mission/plan`. Supply a total number of minutes, a protected reserve and up to 64 work units. Each unit declares its cost, priority and dependencies. For example, with 30 minutes total and 10 reserved, a 12-minute build followed by a 5-minute review leaves 3 minutes unallocated. A 25-minute task is deferred, as are tasks depending on it.

The [planner](backend/app/mission.py) validates dependencies, then chooses the highest-priority ready task that fits. Ties use the task ID for stable results. It makes a feasible plan, not an optimal schedule. It does not execute, persist, spend, or control a real device.

When a handoff is waiting on several intermediate tasks, check `root_budget_blockers`. It identifies the underlying tasks that are ready but do not fit, lists the distinct downstream tasks each one blocks (even through multiple paths), and gives the extra minutes needed to fit that root without touching the reserve. Results rank by number of blocked tasks, then by fewer extra minutes and stable ID. A task may depend on several roots; clearing one does not guarantee its downstream work will fit. This is a decision aid for a human team, not an instruction to spend the reserve.

[See the HTTP tests](backend/tests/test_mission.py).

## Check the React component

With Node.js 22 or later:

```bash
cd frontend
npm ci
npm test
```

The test command first compiles TypeScript with strict checks, then tests rendered output for the empty state, task details and the status control. This is a component example, not a hosted React app or browser end-to-end suite.

## Contribute

Start with a small issue or PR that explains the expected behavior and points to a failing or new test. For a production adaptation or integration, use the [project contact page](https://www.kevinmarville.com/#devis).

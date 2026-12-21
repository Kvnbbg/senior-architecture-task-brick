# Project map: Small FastAPI and React reference

## Where you are

[HTTP router](backend/app/router.py) → [service](backend/app/service.py) → in-memory task store. [TaskList](frontend/src/components/TaskList.tsx) displays the returned data.

## What you can change

Implement one endpoint behavior or one component improvement and add a real regression test. Use the existing HTTP test fixture and React render suite.

## What stays out of scope

Do not assume database persistence, production authentication, or multi-worker coordination. Never change tests merely to give a green result.

## Interactions, units and invariants

After creating one valid task the accessible count increases by one; reading or changing its status does not change the total; deletion decreases it by one. A filtered result contains only matching states, and a rejected update must not modify the task.

## Planning a software sortie

`POST /mission/plan` is read-only planning. Invariant: allocated work + unallocated minutes + protected reserve = total budget. Every dependency precedes its dependent. Unknown dependencies and cycles are rejected; insufficient budget holds work instead of using the reserve.

## Resources and verification

Run `python -m pytest` from `backend/` and `npm test` from `frontend/` as applicable. Type-check and rendered output are not a browser end-to-end run.

## Mission brief: go, hold or return

- **Go:** the task, permitted paths, test environment and safe return point are clear. Record the branch or starting commit.
- **Hold:** a dependency, credential, unverified measurement or unclear permission blocks the next step. Do not spend or consume a shared quota to see what happens.
- **Return:** stop on an unexpected write, use the project's documented recovery route, and preserve the error and the last known state. A reversible local edit is not the same as a live deployment.

Report the observation, unit and window; for an actual budget, use `remaining = approved limit − measured usage`. If either value is unknown, the remainder is unknown. A game resource follows its documented rules, not the compute or money budget.

## Before handing back a change

State the affected paths, one useful outcome, the command or manual check actually run, and the remaining uncertainty. Choose the smallest repeatable check before running a full stack. For any resource you touch, define its unit, what can change it, its bounds, and the zero or error case. Do not silently turn a quota, game balance or activity count into money.

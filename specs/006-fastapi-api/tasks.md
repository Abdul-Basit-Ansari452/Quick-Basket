# Tasks: FastAPI API (Feature 6)

- Plan: `specs/006-fastapi-api/plan.md`

> Each task takes 30 minutes or less. Write tests before code. Tick [x] only when the check passes.

- [x] 1 (API): Add failing offline API tests for `/health` and `/chat` basic response/thread_id behavior | Files: `tests/test_api.py` | Done when: red tests fail before API module exists.
- [x] 2 (G8/API): Add failing offline tests for refund approval gating via `/chat` (needs approval, then approve) | Files: `tests/test_api.py` | Done when: red tests cover interrupt/resume flow.
- [x] 3 (validation): Add failing tests for invalid payloads returning 422 | Files: `tests/test_api.py` | Done when: red tests cover bad requests.
- [x] 4 (API): Implement `copilot/api.py` with FastAPI app, Pydantic models, and delegation to agent/safety/logs | Files: `copilot/api.py` | Done when: API tests pass.
- [x] 5 (deps): Add required FastAPI/test dependencies for offline API tests | Files: `pyproject.toml`, `uv.lock` | Done when: `uv run pytest` can import/run API tests.
- [x] 6 (verification): Run `uv run pytest` offline | Files: none (test run) | Done when: all tests are green.
- [x] Last: run `uv run pytest`, set the spec status to Checked/Done as appropriate | Done when: tests are green and status matches reality.


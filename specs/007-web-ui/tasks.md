# Tasks: Web UI for support chat (Feature 7)

- Plan: `specs/007-web-ui/plan.md`

> Each task takes 30 minutes or less. Write tests before code. Tick [x] only when the check passes.

- [x] 1 (UI-2): Add failing offline tests for `GET /` serving HTML UI and static asset routes (`/static/styles.css`, `/static/app.js`) | Files: `tests/test_web_ui.py` | Done when: tests fail before UI/static serving is implemented.
- [x] 2 (UI-2/UI-3/UI-6): Implement minimal FastAPI static/UI serving in `create_app` (index route + static mount) without changing business logic | Files: `copilot/api.py` | Done when: Task 1 passes and existing API routes still work.
- [x] 3 (UI-1/UI-7): Create responsive HTML/CSS layout (header, health dot, transcript, quick actions, input, new chat, approval banner/modal) | Files: `web/index.html`, `web/styles.css` | Done when: page renders cleanly on desktop/mobile widths.
- [x] 4 (UI-2/UI-3/UI-4/UI-5/UI-6): Implement vanilla JS chat flow (`/health`, `/chat`, thread persistence/reset, safe text rendering, loading/error/approval handling) | Files: `web/app.js` | Done when: manual flow works against API and no unsafe innerHTML is used for message rendering.
- [x] 5 (regression): Run offline tests and confirm existing API tests still pass | Files: `tests/test_api.py`, `tests/test_web_ui.py` | Done when: `uv run pytest -q` is green.
- [x] 6 (docs): Update specs index with `007-web-ui` | Files: `specs/README.md` | Done when: index includes new feature mapping.
- [x] Last: run `uv run pytest`, set the spec status to Checked (offline tests passing) | Done when: all tests are green

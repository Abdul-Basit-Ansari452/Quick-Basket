# Plan: Web UI for support chat (Feature 7)

- Spec: `specs/007-web-ui/spec.md`

> A plan says HOW. Do not add new rules here. If a rule is missing, add it to the spec first.

## 1. Approach
- Create a `web/` static UI (HTML/CSS/vanilla JS) with a clean staff chat layout and approval controls.
- Use browser `fetch` to call `/health` and `/chat`; keep `thread_id` in memory and localStorage.
- Render transcript messages with DOM element creation + `textContent` (no unsafe HTML rendering) and show loading/error/approval states.
- Update `copilot/api.py` minimally to serve `index.html` at `/` and static assets under `/static` via FastAPI static file support, without changing store/safety/agent/logs logic.
- Add offline `TestClient` tests for UI/static routes and existing API endpoints.

## 2. Files
| File | New or changed | What it does |
|---|---|---|
| `specs/007-web-ui/spec.md` | New | UI feature spec (WHAT/WHY) |
| `specs/007-web-ui/plan.md` | New | UI implementation plan |
| `specs/007-web-ui/tasks.md` | New | Task checklist |
| `web/index.html` | New | Staff chat UI structure |
| `web/styles.css` | New | Responsive/accessible styling |
| `web/app.js` | New | Vanilla JS chat/health/approval logic |
| `copilot/api.py` | Changed (minimal) | Serves UI at `/` and static assets |
| `tests/test_web_ui.py` | New | Offline tests for UI/static/API smoke |
| `specs/README.md` | Changed | Adds `007-web-ui` index row |

## 3. Data
- Browser-side state:
  - `threadId` (string or null), persisted to `localStorage` key (e.g. `qb_thread_id`)
  - `pendingApproval` (boolean/object from API interrupt)
  - `isLoading` (boolean)
- API payloads reused:
  - chat message: `{"message": "...", "thread_id": "..."}`
  - decision: `{"thread_id": "...", "decision": "approve"|"reject", "reason"?: "..."}`

## 4. Functions
| Function | Input | Output | Rules |
|---|---|---|---|
| `checkHealth()` (JS) | none | updates status dot/text | UI-2, UI-5 |
| `sendMessage(text)` (JS) | message string | renders reply / approval state | UI-2, UI-3, UI-4, UI-5 |
| `sendDecision(decision)` (JS) | approve/reject | renders result / clears approval state | UI-6 |
| `resetChat()` (JS) | none | clears transcript/thread state | UI-3 |
| `renderMessage(role, text)` (JS) | role/text | DOM message bubble | UI-4 |
| `create_app(...)` (Python) | optional injected deps | FastAPI app serving API + UI | UI-2, no business-rule changes |

## 5. Screens
- Header: QuickBasket branding/title + health status dot/label.
- Main panel: chat transcript (user/assistant messages), loading indicator, error area.
- Controls: quick-action buttons, message textarea/input, Send button, New Chat button.
- Approval UI: banner/modal shown when refund approval is needed with Approve/Reject buttons.

## 6. Test plan
| Test name | Checks criterion | Test file |
|---|---|---|
| `test_web_ui_index_returns_html` | UI-2/UI-7 smoke (served) | `tests/test_web_ui.py` |
| `test_web_ui_static_assets_served` | UI-1 asset serving | `tests/test_web_ui.py` |
| `test_health_endpoint` (existing) | API still works | `tests/test_api.py` |
| `test_chat_returns_thread_id_and_reply_and_masks_pii` (existing) | API/chat still works | `tests/test_api.py` |
| `test_chat_invalid_payload_returns_422` (existing) | validation still works | `tests/test_api.py` |

## 7. Risks
- Root route/static mount conflicts with API routes; mitigate by explicit `/` route + `/static` mount.
- XSS via message rendering; mitigate by `textContent`-only rendering.
- UI/approval flow drift from API contract; mitigate with manual payload alignment and existing API tests.
- Serving files from wrong path in tests; mitigate by resolving `web/` relative to project root.

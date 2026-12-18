# Plan: FastAPI API (Feature 6)

- Spec: `specs/006-fastapi-api/spec.md`

> A plan says HOW. Do not add new rules here. If a rule is missing, add it to the spec first.

## 1. Approach
- Implement `copilot/api.py` with a `create_app()` factory for dependency injection (model/store/log path).
- Define Pydantic v2 request/response schemas and validate chat payloads (message XOR decision).
- Delegate chat execution to the existing LangChain agent and use existing safety/logging helpers.
- Handle refund approval interrupts by returning `needs_approval` and resuming with `Command(resume=...)` on decision.

## 2. Files
| File | New or changed | What it does |
|---|---|---|
| `copilot/api.py` | Implemented | FastAPI app, `/health`, `/chat`, payload validation, agent delegation |
| `tests/test_api.py` | Implemented | Offline API tests with `TestClient` and fake model/store |
| `copilot/agent.py` | Existing dependency | Agent + tool/HITL behavior |
| `copilot/logs.py` | Existing dependency | API event logging |
| `copilot/safety.py` | Existing dependency | Reply masking |

## 3. Data
- Request: `message?`, `thread_id?`, `decision?`, `reason?`.
- Response: `thread_id`, `reply`, `status` (`ok|needs_approval|completed`), optional `interrupt` payload.
- App-scoped state: injected model/store/log path and lazily created agent.

## 4. Functions
| Function | Input | Output | Rules |
|---|---|---|---|
| `create_app(model=None, store=None, log_path="logs/copilot.jsonl")` | optional deps | FastAPI app | contract/delegation/no global mutable business state |
| `health()` | none | status dict | API-a |
| `chat(req)` | `ChatRequest` | `ChatResponse` | API-b/c/d/e, G8 |

## 5. Screens
- No UI; JSON HTTP endpoints (`/health`, `/chat`).

## 6. Test plan
| Test name | Checks criterion | Test file |
|---|---|---|
| `test_health_endpoint` | API-a | `tests/test_api.py` |
| `test_chat_returns_thread_id_and_reply_and_masks_pii` | API-b | `tests/test_api.py` |
| `test_chat_refund_approval_gating` | API-c/API-d/G8 | `tests/test_api.py` |
| `test_chat_invalid_payload_returns_422` | API-e | `tests/test_api.py` |

## 7. Risks
- API/agent interrupt payload shape drift; mitigated by tests around approve flow.
- Accidentally leaking PII in replies/logs; mitigated by masking and tests.
- Duplicate business logic creeping into endpoint; mitigated by delegation-only design.

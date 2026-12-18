# Spec: FastAPI API (Feature 6)

- Feature: `006-fastapi-api`
- Status: Checked (implemented, offline tests passing)

> A spec says WHAT and WHY. Do not write code, file names or libraries here.

## 1. Goal
QuickBasket needs an HTTP interface for the copilot so other clients (such as a future UI or service integration) can chat with the same agent logic. This feature exposes a small FastAPI app that delegates to existing agent/safety/logging components.

## 2. User stories
- As a frontend/service developer, I want a `/health` endpoint, so that I can check service availability.
- As a frontend/service developer, I want a `/chat` endpoint with `thread_id`, so that I can continue a conversation.
- As a manager, I want refund approvals enforced through the API flow, so that refunds are not issued without an explicit decision.
- As a developer, I want request validation and dependency injection, so that invalid payloads fail clearly and tests run offline.

## 3. Rules
- API must delegate to existing modules (`build_agent`, `mask_pii`, `log_event`) and not duplicate business rules.
- `/health` returns service status.
- `/chat` accepts either a new user `message` or a refund `decision` (`approve`/`reject`) for an existing `thread_id` flow; invalid payloads return validation error (422).
- API responses include `thread_id` and a safe reply; PII must be masked in replies/logged message content.
- Refund tool actions must remain approval-gated (interrupt before execution; approve resumes; reject does not issue).
- No global mutable business state; app wiring may hold app-scoped injected dependencies.

## 4. Acceptance criteria
- API-a: Given a running app, when `GET /health` is called, then response is 200 with `{"status":"ok"}`.
- API-b: Given a valid chat message and `thread_id`, when `POST /chat` is called, then response is 200 with same `thread_id`, reply text, and no raw phone number leakage.
- API-c: Given a refund-triggering message, when `POST /chat` is called, then response indicates `needs_approval`, includes interrupt info, and no refund is issued yet.
- API-d: Given a pending refund approval thread and `{"thread_id":..., "decision":"approve"}`, when `POST /chat` is called, then refund is issued and response status is completed/ok.
- API-e: Given invalid payloads (missing message/decision, bad decision), when `POST /chat` is called, then response is 422.

## 5. Edge cases
- Empty/whitespace-only message is treated as invalid for message submission.
- Decision payload may include optional reason.
- API masks reply text before returning/logging final output.
- Internal processing errors return a 500-style API error without leaking secrets.

## 6. Not included
- Authentication/authorization.
- Frontend UI.
- Streaming responses.
- Persistent database/session store beyond in-memory agent checkpointing.

## 7. Questions and client answers
| Question | Client's answer |
|---|---|
| Should API duplicate refund logic? | No. Delegate to existing agent/store/safety/logs modules. |
| Must tests be offline? | Yes. Use FastAPI TestClient + fake model/store. |

## 8. Change log
- v1 (2026-03-13): documented implemented FastAPI endpoint and offline tests.

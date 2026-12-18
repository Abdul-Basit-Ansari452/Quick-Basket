# Spec: Web UI for support chat (Feature 7)

- Feature: `007-web-ui`
- Status: Checked (implemented, offline tests passing)
<!-- Draft = being written. Checked = you checked it against the brief. Done = merged. -->

> A spec says WHAT and WHY. Do not write code, file names or libraries here.

## 1. Goal
QuickBasket support staff need a simple browser UI to use the copilot without the terminal. This feature provides a clean, responsive staff-facing chat screen that talks to the existing FastAPI endpoints, keeps the conversation thread, and makes refund-approval decisions explicit and safe.

## 2. User stories
- As a support agent, I want a chat screen in the browser, so that I can ask about orders, products, and refunds easily.
- As a support agent, I want quick-action buttons, so that common requests are faster to send.
- As a support agent, I want to see service health status, so that I know if the API is available.
- As a manager/staff reviewer, I want a clear approval prompt when a refund needs confirmation, so that I can approve or reject safely.
- As a support agent, I want a "New Chat" action, so that I can start a fresh thread without mixing conversations.

## 3. Rules
- UI-1: The UI uses only plain HTML, CSS, and vanilla JavaScript (no React/npm/build tools).
- UI-2: The UI calls existing API endpoints (`/health`, `/chat`) and does not duplicate business rules.
- UI-3: The UI keeps a `thread_id` for the current conversation and sends it with chat/decision requests; "New Chat" resets it.
- UI-4: Assistant/user messages are rendered safely using text-safe DOM APIs (no unsafe HTML injection) to prevent XSS.
- UI-5: The UI shows loading and error states for network/API issues.
- UI-6: When API returns a refund approval-needed response, the UI shows an approval banner/modal and allows Approve/Reject decisions.
- UI-7: The UI is clean, readable, accessible, and mobile-friendly.
- G7/G8 preserved: UI displays backend responses as-is (masked by backend) and does not bypass refund approval.

## 4. Acceptance criteria
- UI-1-a: Given the web UI files, when inspected, then they contain only HTML/CSS/vanilla JS assets (no framework/build config).
- UI-2-a: Given the API is running, when the page loads, then it calls `/health` and shows an online/offline health indicator.
- UI-2-b: Given a user sends a message, when the request completes, then the UI calls `/chat` and displays the reply in the transcript.
- UI-3-a: Given a chat response containing a `thread_id`, when the next message is sent, then the same `thread_id` is reused.
- UI-3-b: Given the user clicks "New Chat", when they send the next message, then a fresh conversation/thread is used and the transcript is reset.
- UI-4-a: Given a reply containing HTML-like text, when rendered, then it appears as plain text (not executed HTML).
- UI-5-a: Given a request in progress, when waiting for API, then a loading state is visible and send controls are disabled appropriately.
- UI-5-b: Given the API request fails, when the error is handled, then a user-friendly error message is shown.
- UI-6-a: Given `/chat` returns `status` indicating approval is needed, when response is received, then an approval banner/modal is shown with Approve and Reject actions.
- UI-6-b: Given the user clicks Approve or Reject, when sent to `/chat`, then the decision is submitted with the current `thread_id` and the resulting reply is shown.
- UI-7-a: Given a mobile-width screen, when viewing the UI, then layout remains usable without horizontal overflow.

## 5. Edge cases
- `/health` fails on load: UI shows offline status but chat can still be attempted.
- User submits empty message: UI prevents send.
- Approval required but user starts new chat: pending approval UI is cleared with the thread.
- Backend returns 422/500: UI shows error and keeps transcript usable.
- `thread_id` stored in localStorage is missing/corrupt: UI falls back to a new in-memory thread.

## 6. Not included
- Authentication/login.
- Streaming responses.
- Admin dashboards/analytics UI.
- Changes to refund/store/safety business rules.
- React/Vue/Next/Tailwind/npm build pipeline.

## 7. Questions and client answers
| Question | Client's answer |
|---|---|
| Can we use React/Next? | No. Use only plain HTML, CSS, and vanilla JavaScript. |
| How should refund approval be handled? | Show an approval modal/banner and send approve/reject decision to existing `/chat` flow. |
| How to prevent XSS in chat rendering? | Render message text with safe DOM text APIs (`textContent`), no unsafe `innerHTML`. |

## 8. Change log
- v1 (2026-03-13): initial spec for plain HTML/CSS/JS QuickBasket web UI.

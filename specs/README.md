# specs folder

Each feature gets its own folder with 3 files:

```
specs/
  001-store-and-tools/
    spec.md    WHAT we build and WHY (rules, acceptance criteria)
    plan.md    HOW we build it (files, functions, LangChain parts, tests)
    tasks.md   Small steps in order, each with a check
  002-safety-and-guardrails/
  003-agent-and-orchestration/
  004-logs-and-cli/
  005-evals-and-ci/
  006-fastapi-api/
  007-web-ui/
```

- `_templates/` has empty files to copy.
- `_example-library-loans/` shows filled files for a different app. Use it to see the level of detail. Do not copy it.

## Feature index

| Spec folder | What it covers | Main code files | Main test files | Status |
|---|---|---|---|---|
| `001-store-and-tools/` | Store data lookups, PII masking integration, refund/ticket business rules (plain Python) | `copilot/store.py`, `copilot/safety.py` (integration) | `tests/test_store.py`, `tests/test_safety.py` | Checked (impl + offline tests passing; pending merge/PR as recorded) |
| `002-safety-and-guardrails/` | PII masking and unsafe-input blocking helpers | `copilot/safety.py` | `tests/test_safety.py` | Checked |
| `003-agent-and-orchestration/` | LangChain 1.x agent, 5 contract tools, guardrails, HITL refund approval | `copilot/agent.py` | `tests/test_agent.py`, `tests/fakes.py` | Checked |
| `004-logs-and-cli/` | JSONL logging, log summary, CLI (`chat`, `logs`, `triage`) | `copilot/logs.py`, `copilot/cli.py` | `tests/test_logs_and_cli.py` | Checked |
| `005-evals-and-ci/` | Eval case files, offline eval smoke tests, GitHub Actions CI | `evals/cases.jsonl`, `evals/attacks.jsonl`, `evals/pii_cases.jsonl`, `.github/workflows/ci.yml` | `tests/test_evals_offline.py` | Checked |
| `006-fastapi-api/` | FastAPI `/health` and `/chat` endpoint delegating to agent/safety/logs | `copilot/api.py` | `tests/test_api.py` | Checked |
| `007-web-ui/` | Plain HTML/CSS/vanilla JS staff chat UI served by FastAPI (health, chat, thread reset, refund approval) | `web/index.html`, `web/styles.css`, `web/app.js`, `copilot/api.py` | `tests/test_web_ui.py`, `tests/test_api.py` | Draft (implemented, offline tests passing) |

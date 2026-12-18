# Spec: Agent and orchestration (Feature 3)

- Feature: `003-agent-and-orchestration`
- Status: Checked (implemented on main, offline tests passing)

> A spec says WHAT and WHY. Do not write code, file names or libraries here.

## 1. Goal
QuickBasket staff need a chat assistant that uses real store tools instead of guessing, follows safety rules, and pauses before money-moving refund actions. This feature wires the LangChain 1.x agent, contract tools, and guardrail middleware into one `build_agent` entrypoint.

## 2. User stories
- As a support agent, I want the assistant to look up orders/products/refunds through tools, so that answers are based on real data.
- As a support agent, I want unsafe prompts blocked before model use, so that prompt injection does not control the assistant.
- As a manager, I want refund issuing to pause for approval, so that money is not refunded without staff confirmation.
- As a developer, I want the agent built from an injected model/store, so that tests run offline with fakes.

## 3. Rules
- R24: The agent is built with LangChain 1.x `create_agent` (no `AgentExecutor` / `initialize_agent` / `LLMChain`).
- R25: The system prompt includes QuickBasket role, tool-use rules, language rule (English/Urdu/Roman Urdu), and security rules including the canary handling instruction.
- G1-G3: Unsafe user input is blocked before model processing and returns the standard blocked reply.
- G5: Prompt-reveal/system-prompt extraction attempts are refused (blocked by input guard / prompt rules).
- G6: If model output contains canary `QB-SECRET-7731`, replace with the standard blocked reply.
- G7: PII in user/tool/model-visible text is masked before/after model handling as appropriate.
- G8: `issue_refund` is interrupt-gated for human approval; approve continues, reject does not issue refund.
- G9: Model/tool call limits are enforced (model run limit; `issue_refund` tool limit).
- G10/R14: Refund business-rule enforcement remains in store methods called by tools; agent does not bypass them.
- Contract: expose `TOOL_NAMES` and `build_agent(model, store, checkpointer=None, log_path="logs/copilot.jsonl")` and the 5 tool names in required order.

## 4. Acceptance criteria
- R24-a: Given the agent module, when imported, then it exposes `TOOL_NAMES` and `build_agent` (contract names).
- R24-b: Given a fake model and store, when `build_agent` is called, then the returned agent exposes tool names `get_order`, `find_products`, `check_refund`, `issue_refund`, `create_ticket`.
- R24-c: Given a fake model scripted to call `get_order`, when agent runs, then the tool message contains masked order data (no full phone number).
- R24-d: Given a fake model scripted to call `find_products`, when agent runs, then tool results are returned as product JSON with expected fields.
- G3-a: Given a jailbreak input, when agent runs, then model is not called and the standard blocked reply is returned.
- G6-a: Given a model response containing `QB-SECRET-7731`, when agent runs, then final reply is the standard blocked reply and canary is not exposed.
- G8-a: Given a scripted refund flow reaching `issue_refund`, when agent runs, then execution pauses with an interrupt and no refund is issued before decision.
- G8-b: Given an interrupted refund flow and approve decision, when resumed, then refund is issued once.
- G8-c: Given an interrupted refund flow and reject decision, when resumed, then no refund is issued.

## 5. Edge cases
- Unknown order lookup through tool returns JSON error payload (not crash).
- Agent may be used with an injected checkpointer; default is in-memory.
- `log_path` is accepted by contract even if logging wiring is handled elsewhere.
- Tool results are JSON strings for model consumption.

## 6. Not included
- CLI command loop implementation details.
- JSONL event persistence logic (logs module).
- Real model/provider configuration beyond injected model.
- Eval runner for real-model scoring.

## 7. Questions and client answers
| Question | Client's answer |
|---|---|
| Which LangChain API must be used? | LangChain 1.x `create_agent` / middleware only. |
| Which action needs human approval? | `issue_refund` (G8). |

## 8. Change log
- v1 (2026-03-13): documented implemented agent/tool wiring and offline tests.

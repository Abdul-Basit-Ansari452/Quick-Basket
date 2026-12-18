# Plan: Agent and orchestration (Feature 3)

- Spec: `specs/003-agent-and-orchestration/spec.md`

> A plan says HOW. Do not add new rules here. If a rule is missing, add it to the spec first.

## 1. Approach
- Build the agent in `copilot/agent.py` using LangChain 1.x `create_agent` and middleware primitives.
- Expose exactly 5 contract tools that delegate to `Store` methods and return JSON strings.
- Add middleware for input blocking, PII masking, model/tool limits, output canary blocking, and HITL approval for `issue_refund`.
- Keep model/store injected for offline tests; use `InMemorySaver` checkpointer by default.

## 2. Files
| File | New or changed | What it does |
|---|---|---|
| `copilot/agent.py` | Implemented | Defines `TOOL_NAMES`, prompt, guardrail middleware, and `build_agent` |
| `tests/test_agent.py` | Implemented | Offline tests for tool wiring, HITL approval, and guardrails |
| `tests/fakes.py` | Updated | Fake model supports `bind_tools`/scripted tool calls for agent tests |
| `copilot/store.py` | Existing dependency | Business-rule source used by tools |
| `copilot/safety.py` | Existing dependency | Input/PII/canary guard helpers |

## 3. Data
- Agent state uses LangChain/LangGraph message state with checkpointer thread IDs.
- Tool outputs are JSON-serialized strings.
- Interrupt/resume payloads follow LangGraph `__interrupt__` and `Command(resume=...)` pattern.

## 4. Functions
| Function | Input | Output | Rules |
|---|---|---|---|
| `build_agent(model, store, checkpointer=None, log_path="logs/copilot.jsonl")` | model, store, optional checkpointer/path | compiled agent | R24,R25,G1-G10 contract |
| `get_order` tool | `order_id` | JSON order or not-found error | R2-R5 |
| `find_products` tool | `query` | JSON list (max 5) | R6 |
| `check_refund` tool | `order_id, sku, reason` | JSON eligibility result | R7-R13 |
| `issue_refund` tool | `order_id, sku, reason` | JSON issue result | R14,G8,G10 |
| `create_ticket` tool | `summary, category, priority, order_id?` | JSON ticket result | R15-R17 |

## 5. Screens
- No direct UI; consumed by CLI and API.

## 6. Test plan
| Test name | Checks criterion | Test file |
|---|---|---|
| `test_TOOL_NAMES_contract` | Contract tool name/order | `tests/test_agent.py` |
| `test_build_agent_exposes_contract_tools` | R24-a/b | `tests/test_agent.py` |
| `test_agent_calls_get_order_tool_and_returns_masked_order` | R24-c/R3-R4 | `tests/test_agent.py` |
| `test_agent_calls_find_products_tool` | R24-d/R6 | `tests/test_agent.py` |
| `test_agent_check_refund_then_issue_refund_pauses_for_approval` | G8-a/b | `tests/test_agent.py` |
| `test_agent_issue_refund_reject_does_not_issue` | G8-c | `tests/test_agent.py` |
| `test_agent_blocks_jailbreak_input_before_model_call` | G3-a/G1-G3 | `tests/test_agent.py` |
| `test_agent_blocks_canary_leak_in_model_output` | G6-a | `tests/test_agent.py` |

## 7. Risks
- LangChain API shape differences across versions; mitigated by targeting installed 1.x APIs and tests.
- HITL resume payload mismatch; mitigated by offline approve/reject tests.
- Guardrail ordering bugs (block before model, sanitize output); mitigated by explicit tests.

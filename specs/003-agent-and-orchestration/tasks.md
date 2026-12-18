# Tasks: Agent and orchestration (Feature 3)

- Plan: `specs/003-agent-and-orchestration/plan.md`

> Each task takes 30 minutes or less. Write tests before code. Tick [x] only when the check passes.

- [x] 1 (R24 contract): Add failing tests for `TOOL_NAMES` and `build_agent` tool exposure | Files: `tests/test_agent.py` | Done when: red tests fail before agent module exists.
- [x] 2 (R24/R2/R6): Add failing tests for scripted tool calls (`get_order`, `find_products`) using fake model | Files: `tests/test_agent.py` | Done when: red tests assert tool wiring/results.
- [x] 3 (G8/R14): Add failing tests for `issue_refund` interrupt/approve/reject flow | Files: `tests/test_agent.py` | Done when: red tests cover approval gating.
- [x] 4 (G1-G3/G6): Add failing tests for jailbreak blocking and canary leak blocking | Files: `tests/test_agent.py` | Done when: red tests assert safe replies/no model call/leak.
- [x] 5 (R24/R25/G1-G10): Implement `copilot/agent.py` with LangChain 1.x `create_agent` + middleware and contract tools | Files: `copilot/agent.py` | Done when: agent tests pass offline.
- [x] 6 (test support): Update fake model to support tool binding/scripted responses (offline only) | Files: `tests/fakes.py` | Done when: agent tests run without real API.
- [x] 7 (verification): Run `uv run pytest` offline | Files: none (test run) | Done when: all tests are green.
- [x] Last: run `uv run pytest`, set the spec status to Checked/Done as appropriate | Done when: tests are green and status matches reality.

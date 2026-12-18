# Plan: Logs and CLI (Feature 4)

- Spec: `specs/004-logs-and-cli/spec.md`

> A plan says HOW. Do not add new rules here. If a rule is missing, add it to the spec first.

## 1. Approach
- Implement `copilot/logs.py` as JSONL append + summarizer with masking/redaction/truncation.
- Implement `copilot/cli.py` argparse commands (`chat`, `logs`, `triage`) with injectable model/store/input/print for tests.
- Keep CLI chat simple: thread-id loop, `new`/`exit`, log message_in/message_out/errors.
- Reuse `build_agent` and `Store`; no duplicate business rules.

## 2. Files
| File | New or changed | What it does |
|---|---|---|
| `copilot/logs.py` | Implemented | `log_event` JSONL writer and `summarize_logs` aggregator |
| `copilot/cli.py` | Implemented | CLI entrypoint and commands |
| `tests/test_logs_and_cli.py` | Implemented | Offline tests for logs and CLI behavior |
| `copilot/agent.py` | Existing dependency | Agent used by chat command |
| `copilot/config.py` | Existing dependency | Default model/date for CLI runtime |

## 3. Data
- Log rows are JSON objects with `time`, `level`, `event` plus event-specific fields.
- Summary output keys: `messages_in`, `messages_out`, `tool_calls`, `tool_errors`, `blocked`, `refunds_approved`, `refunds_rejected`, `errors`.
- Default log path: `logs/copilot.jsonl`.

## 4. Functions
| Function | Input | Output | Rules |
|---|---|---|---|
| `log_event(path, event, level="INFO", **fields)` | path/event/fields | event dict | L1-L4,L6 |
| `summarize_logs(path)` | path | counts dict | L7 |
| `main(argv=None, model=None, store=None, input_fn=input, print_fn=print)` | CLI args + injectable deps | exit code | L8/R27 |

## 5. Screens
- Terminal chat prompt (`you>`) and log summary/lines printed to stdout.

## 6. Test plan
| Test name | Checks criterion | Test file |
|---|---|---|
| `test_log_event_writes_jsonl_and_returns_dict` | L1-a/L2-a | `tests/test_logs_and_cli.py` |
| `test_log_event_masks_pii_and_truncates_text` | L4-a/L6 nested masking | `tests/test_logs_and_cli.py` |
| `test_log_event_guardrail_text_truncated_and_masks_pii` | L4-b | `tests/test_logs_and_cli.py` |
| `test_log_event_redacts_secrets_and_api_keys` | L6-a | `tests/test_logs_and_cli.py` |
| `test_summarize_logs_counts` | L7-a | `tests/test_logs_and_cli.py` |
| `test_summarize_logs_missing_file_returns_zeros` | L7-b | `tests/test_logs_and_cli.py` |
| `test_cli_logs_command_prints_summary` | L8-a | `tests/test_logs_and_cli.py` |
| `test_cli_logs_last_prints_lines` | L8-b | `tests/test_logs_and_cli.py` |
| `test_cli_chat_handles_exit_and_new` | L8-c | `tests/test_logs_and_cli.py` |

## 7. Risks
- Logging secrets accidentally via nested fields; mitigated by recursive sanitization/redaction tests.
- CLI blocking/hanging in tests; mitigated by injected input/print/model/store.
- Log file encoding issues on Windows; mitigated by explicit UTF-8 reads/writes.

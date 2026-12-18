# QuickBasket Support Copilot

QuickBasket Support Copilot is a beginner-friendly AI support assistant for QuickBasket staff (Karachi). It uses **LangChain 1.x** to look up orders/products, check refund eligibility with plain Python rules, mask personal data, write JSONL logs, and pause for staff approval before issuing refunds.

## Project architecture

The main code lives in `copilot/`:

- `config.py` - Loads settings from `.env` and creates the chat model (`get_model()`), plus the store date (`store_today()`). This is the only place that creates the model.
- `store.py` - Plain Python business/data rules (no AI). Loads order/product data, normalizes order IDs, checks refund eligibility, issues refunds, and creates tickets.
- `safety.py` - Safety helpers: masks PII (`[PHONE]`, `[CNIC]`, `[EMAIL]`, `[CARD]`) and blocks unsafe input (`empty`, `too_long`, `jailbreak`).
- `agent.py` - Builds the LangChain 1.x agent (`create_agent`) and wires the 5 tools (`get_order`, `find_products`, `check_refund`, `issue_refund`, `create_ticket`) with guardrails.
- `logs.py` - Writes JSONL log events (`log_event`) and summarizes logs (`summarize_logs`) while masking sensitive data.
- `cli.py` - Command-line app for staff (`chat`, `logs`, `triage`).

Other folders:
- `tests/` - offline pytest tests (uses fake model, no real API calls)
- `evals/` - support/attack/PII eval case files
- `data/` - made-up orders/products/policies
- `specs/` - feature spec/plan/tasks docs

## Setup (with uv)

1. Install Python 3.12+ and [uv](https://docs.astral.sh/uv/).
2. Install dependencies:

```bash
uv sync
```

3. Create your local `.env` file (do not commit it):

```bash
cp .env.example .env
```

Then set the values in `.env` (API key/model/settings). `.env` is ignored by git.

## Run tests (offline)

```bash
uv run pytest
```

Tests are designed to run offline and do not require a real OpenAI API key.

## Run the CLI chat

```bash
uv run python -m copilot.cli chat
```

In chat:
- type your message and press Enter
- type `new` to start a new chat
- type `exit` to quit

You can also view logs:

```bash
uv run python -m copilot.cli logs
uv run python -m copilot.cli logs --last 20
```

## Notes

- All data in `data/` is made-up (no real customer data).
- Never commit `.env`, `.venv/`, or `logs/`.


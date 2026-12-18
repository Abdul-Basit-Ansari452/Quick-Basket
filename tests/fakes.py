from __future__ import annotations

from typing import Any

from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.messages import AIMessage, BaseMessage
from langchain_core.outputs import ChatGeneration, ChatResult


class FakeChatModel(BaseChatModel):
    """Deterministic fake chat model for offline unit and integration tests.

    Contract notes (S6): returns scripted replies (plain text or tool calls),
    records every list of messages it receives, and works with LangChain's
    create_agent (accepts bind_tools). Never uses the network.
    """

    responses: list[Any] = ["OK"]
    calls: list[list[BaseMessage]] = []
    bound_tools: list[Any] = []

    @property
    def _llm_type(self) -> str:
        return "fake-openai-chat"

    def bind_tools(self, tools: Any, **kwargs: Any) -> "FakeChatModel":
        # create_agent binds tools; return a copy-like instance sharing state.
        self.bound_tools = list(tools)
        return self

    @property
    def last_messages(self) -> list[BaseMessage]:
        return self.calls[-1] if self.calls else []

    @property
    def call_count(self) -> int:
        return len(self.calls)

    def _generate(
        self,
        messages: list[BaseMessage],
        stop: list[str] | None = None,
        run_manager: Any = None,
        **kwargs: Any,
    ) -> ChatResult:
        self.calls.append(list(messages))
        idx = min(len(self.calls) - 1, len(self.responses) - 1)
        item = self.responses[idx]
        if isinstance(item, AIMessage):
            message = item
        elif isinstance(item, dict):
            # Convenience: {"content": "...", "tool_calls": [...]}
            message = AIMessage(
                content=item.get("content", ""),
                tool_calls=item.get("tool_calls", []),
            )
        else:
            message = AIMessage(content=str(item))
        return ChatResult(generations=[ChatGeneration(message=message)])

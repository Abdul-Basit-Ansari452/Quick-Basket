from typing import Any
from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.messages import AIMessage, BaseMessage
from langchain_core.outputs import ChatGeneration, ChatResult


class FakeChatModel(BaseChatModel):
    """Deterministic fake chat model for offline unit and integration tests."""

    responses: list[str] = ["OK"]
    call_count: int = 0
    last_messages: list[BaseMessage] = []

    @property
    def _llm_type(self) -> str:
        return "fake-openai-chat"

    def _generate(
        self,
        messages: list[BaseMessage],
        stop: list[str] | None = None,
        run_manager: Any = None,
        **kwargs: Any,
    ) -> ChatResult:
        self.last_messages = list(messages)
        idx = min(self.call_count, len(self.responses) - 1)
        content = self.responses[idx]
        self.call_count += 1
        return ChatResult(generations=[ChatGeneration(message=AIMessage(content=content))])

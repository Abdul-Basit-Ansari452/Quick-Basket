from datetime import date
import pytest
from copilot import config
from tests.fakes import FakeChatModel


def test_store_today_returns_date() -> None:
    today = config.store_today()
    assert isinstance(today, date)


def test_get_model_raises_without_api_key(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    monkeypatch.setattr(config, "load_dotenv", lambda *args, **kwargs: False)
    with pytest.raises(RuntimeError, match="OPENAI_API_KEY"):
        config.get_model()


def test_get_model_uses_env_key_and_model(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("OPENAI_API_KEY", "sk-test-key")
    monkeypatch.setenv("OPENAI_MODEL", "gpt-4o-mini")
    model = config.get_model()
    assert model.model_name == "gpt-4o-mini"


def test_fake_chat_model_is_offline() -> None:
    fake = FakeChatModel(responses=["Hello from fake"])
    result = fake.invoke("hi")
    assert result.content == "Hello from fake"
    assert fake.call_count == 1

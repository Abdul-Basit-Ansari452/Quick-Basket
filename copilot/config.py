import os
from datetime import date
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI

load_dotenv()

DEFAULT_MODEL = "gpt-4o-mini"


def store_today() -> date:
    """Return today's date for store policy and order eligibility checks."""
    return date.today()


def get_model() -> ChatOpenAI:
    """Instantiate the configured OpenAI chat model from environment variables."""
    api_key = os.getenv("OPENAI_API_KEY", "").strip()
    if not api_key:
        raise RuntimeError(
            "OPENAI_API_KEY is missing. Set it in .env (see .env.example)."
        )

    model_name = os.getenv("OPENAI_MODEL", DEFAULT_MODEL).strip() or DEFAULT_MODEL
    return ChatOpenAI(
        model=model_name,
        api_key=api_key,
        temperature=0,
    )


if __name__ == "__main__":
    model = get_model()
    print(f"Model ready: {model.model_name}")

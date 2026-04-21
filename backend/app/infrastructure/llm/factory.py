import os

from app.infrastructure.llm.mock_provider import MockLLMProvider


def get_llm_provider():
    provider = os.getenv("LLM_PROVIDER", "mock")
    if provider == "mock":
        return MockLLMProvider()

    # Extend this branch for real providers.
    return MockLLMProvider()

from config.settings import settings
from backend.llms.base import BaseLLM
from backend.llms.providers.groq import GroqLLM
from backend.llms.providers.google import GoogleLLM


def get_llm() -> BaseLLM:
    if settings.llm_provider == "groq":
        return GroqLLM(model_id=settings.model_id, api_key=settings.groq_api_key)
    elif settings.llm_provider == "google":
        return GoogleLLM(model_id=settings.model_id, api_key=settings.google_api_key)
    else:
        raise ValueError(f"Unknown LLM provider: {settings.llm_provider!r}. Use 'groq' or 'google'.")

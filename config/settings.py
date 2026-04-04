from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # LLM Configuration — swap provider with a single change here
    model_id: str = "llama-3.3-70b-versatile"
    llm_provider: str = "groq"  # "groq" | "google"

    # Groq (free tier — https://console.groq.com)
    groq_api_key: str = ""

    # Google AI Studio (free tier — https://aistudio.google.com)
    google_api_key: str = ""

    # LangSmith tracing (free tier — https://smith.langchain.com)
    # Supports both LANGCHAIN_* and LANGSMITH_* env var conventions
    langchain_tracing_v2: str = "false"
    langchain_api_key: str = ""
    langchain_project: str = "butterfly-effect"
    langsmith_tracing: str = "false"
    langsmith_api_key: str = ""
    langsmith_endpoint: str = ""
    langsmith_project: str = "butterfly-effect"

    # App
    app_host: str = "0.0.0.0"
    app_port: int = 8000
    debug: bool = True

    class Config:
        env_file = ".env"


settings = Settings()

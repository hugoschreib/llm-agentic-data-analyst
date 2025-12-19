import os
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    APP_NAME: str = "LLM Data Analyst"
    DEBUG: bool = True

    PROVIDER: str = "LMSTUDIO" # GEMINI, OPENROUTER, OLLAMA, LMSTUDIO

    GEMINI_API_KEY: str | None = None
    OPENROUTER_API_KEY: str | None = None
    MISTRAL_API_KEY: str = "5lZgHuUvK8fyV43uqTsEA30Sk9zjmZO3"

    OLLAMA_MODEL: str = "mistral"
    OPENROUTER_MODEL: str = "openai/gpt-3.5-turbo"
    GEMINI_MODEL: str = "gemini-pro"

    LMSTUDIO_MODEL: str = "essentialai/rnj-1"
    LMSTUDIO_BASE_URL: str = "http://localhost:1234/v1"

    MISTRAL_MODEL: str = "devstral-2512"
    MISTRAL_BASE_URL: str = "https://api.mistral.ai/v1"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )

settings = Settings()

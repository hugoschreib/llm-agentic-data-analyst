from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_openai import ChatOpenAI
from langchain_ollama import ChatOllama
from langchain_core.language_models.chat_models import BaseChatModel
from app.core.config import settings
from app.core.cost_logger import CostLoggerCallback
from typing import Optional

def get_llm_model(provider: Optional[str] = None, agent_name: str = "Unknown") -> BaseChatModel:
    current_provider = provider.upper() if provider else settings.PROVIDER.upper()
    callbacks = [CostLoggerCallback(agent_name=agent_name)]

    if current_provider == "GEMINI":
        if not settings.GEMINI_API_KEY:
            raise ValueError("GEMINI_API_KEY is not set")
        return ChatGoogleGenerativeAI(
            model=settings.GEMINI_MODEL,
            google_api_key=settings.GEMINI_API_KEY,
            temperature=0,
            convert_system_message_to_human=True,
            callbacks=callbacks
        )

    elif current_provider == "OPENROUTER":
        if not settings.OPENROUTER_API_KEY:
            raise ValueError("OPENROUTER_API_KEY is not set")
        return ChatOpenAI(
            model=settings.OPENROUTER_MODEL,
            api_key=settings.OPENROUTER_API_KEY,
            base_url="https://openrouter.ai/api/v1",
            temperature=0,
            callbacks=callbacks
        )

    elif current_provider == "OLLAMA":
        return ChatOllama(
            model=settings.OLLAMA_MODEL,
            temperature=0,
            callbacks=callbacks
        )

    elif current_provider == "LMSTUDIO":
        return ChatOpenAI(
            model=settings.LMSTUDIO_MODEL,
            base_url=settings.LMSTUDIO_BASE_URL,
            api_key="lm-studio",
            temperature=0,
            callbacks=callbacks
        )

    elif current_provider == "MISTRAL":
        return ChatOpenAI(
            model=settings.MISTRAL_MODEL,
            base_url=settings.MISTRAL_BASE_URL,
            api_key=settings.MISTRAL_API_KEY,
            temperature=0,
            callbacks=callbacks
        )

    else:
        raise ValueError(f"Unsupported PROVIDER: {current_provider}")

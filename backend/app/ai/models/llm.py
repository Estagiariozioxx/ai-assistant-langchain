from __future__ import annotations

from langchain_openai import ChatOpenAI
from app.core.config import settings


def get_llm(*, temperature: float = 0.2) -> ChatOpenAI:
    """
    Retorna um LLM do OpenAI via LangChain.
    Args:
        temperature: Temperatura para controlar a aleatoriedade (0.0-2.0)
    Returns:
        Instância configurada do ChatOpenAI
    """
    return ChatOpenAI(
        model=settings.openai_model,
        api_key=settings.openai_api_key,
        temperature=temperature,
        max_tokens=256,  
    )


"""Utilitários para conversão de mensagens."""

from __future__ import annotations

from langchain.schema import SystemMessage, HumanMessage, AIMessage


def to_lc_messages(messages: list[dict]) -> list:
    """
    Converte mensagens do formato da API para o formato LangChain.
    
    Args:
        messages: Lista de mensagens no formato {"role": "user|assistant|system", "content": "..."}
    
    Returns:
        Lista de mensagens LangChain (SystemMessage, HumanMessage, AIMessage)
    """
    out = []
    for m in messages:
        role = m.get("role")
        content = m.get("content", "")
        if role == "system":
            out.append(SystemMessage(content=content))
        elif role == "assistant":
            out.append(AIMessage(content=content))
        else:
            out.append(HumanMessage(content=content))
    return out


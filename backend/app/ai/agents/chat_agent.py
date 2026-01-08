"""Criação e gerenciamento do agente de chat."""

from __future__ import annotations

from langchain.callbacks.base import BaseCallbackHandler
from langchain.agents import create_tool_calling_agent, AgentExecutor
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder

from app.ai.prompts.system_prompts import get_system_prompt
from app.ai.tools import calculator, weather_open_meteo


# Lista de tools disponíveis para o agente
_TOOLS = [calculator, weather_open_meteo]


def get_agent(llm, callbacks: list[BaseCallbackHandler]) -> AgentExecutor:
    """
    Cria um novo agente de tool-calling (SEM ReAct).
    
    Esse agente permite que o modelo decida sozinho se chama tools ou não,
    usando tool-calling nativo do OpenAI.
    
    Args:
        llm: Instância do LLM configurado
        callbacks: Lista de callbacks para observabilidade
    
    Returns:
        AgentExecutor configurado e pronto para uso
    """
    prompt = ChatPromptTemplate.from_messages(
        [
            ("system", get_system_prompt()),
            MessagesPlaceholder("chat_history"),
            ("human", "{input}"),
            MessagesPlaceholder("agent_scratchpad"),
        ]
    )

    agent = create_tool_calling_agent(llm, _TOOLS, prompt)

    return AgentExecutor(
        agent=agent,
        tools=_TOOLS,
        verbose=False,
        # Mantém baixo para não gastar tokens em loops.
        # Com apenas 2 tools, geralmente 1-2 iterações bastam.
        max_iterations=3,
        handle_parsing_errors=True,
        callbacks=callbacks,
    )


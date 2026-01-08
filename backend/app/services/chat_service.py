"""Serviço de chat - orquestra todos os componentes para processar mensagens."""

from __future__ import annotations

import logging

from langchain.schema import HumanMessage

from app.ai.models.llm import get_llm
from app.ai.agents.chat_agent import get_agent
from app.ai.handlers.tool_usage_callback import ToolUsageCallback
from app.ai.utils.message_converter import to_lc_messages

logger = logging.getLogger(__name__)


async def run_chat(messages: list[dict]) -> str:
    """
    Executa chat usando tool-calling.
    
    Args:
        messages: Lista de mensagens no formato {"role": "user|assistant|system", "content": "..."}
    
    Returns:
        Resposta do agente como string
    """
    # Log da última msg do usuário
    last_user_msg = next((m for m in reversed(messages) if m.get("role") == "user"), None)
    if last_user_msg:
        logger.info(f"Nova mensagem recebida: {last_user_msg.get('content', '')[:120]}")

    llm = get_llm(temperature=0.3)

    # Callback para logs de uso de tools
    tool_callback = ToolUsageCallback()
    
    # Cria agente
    agent = get_agent(llm, callbacks=[tool_callback])

    # Converte histórico e separa última mensagem como input
    lc_messages = to_lc_messages(messages)
    if not lc_messages:
        return "Não entendi sua mensagem."

    chat_history = lc_messages[:-1]
    last_msg = lc_messages[-1]

    # Garante que a última seja do usuário; se não for, tenta achar a última HumanMessage
    user_input = None
    if isinstance(last_msg, HumanMessage):
        user_input = last_msg.content
    else:
        last_human = next((m for m in reversed(lc_messages) if isinstance(m, HumanMessage)), None)
        user_input = last_human.content if last_human else ""

    if not user_input.strip():
        return "Não entendi sua mensagem."

    logger.info("Executando agente")

    try:
        result = await agent.ainvoke(
            {
                "input": user_input,
                "chat_history": chat_history,
            }
        )

        output = result.get("output", "")
        if tool_callback.tools_used:
            logger.info(f"Resposta com tools: {set(tool_callback.tools_used)}")
        else:
            logger.info("Resposta sem tools")

        return output

    except Exception as e:
        logger.error(f"Erro ao executar agente: {e}")
        raise


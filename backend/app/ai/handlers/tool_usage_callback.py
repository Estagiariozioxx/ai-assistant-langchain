"""Callback para rastrear o uso de tools pelo agente."""

from __future__ import annotations

import logging
from typing import List

from langchain.callbacks.base import BaseCallbackHandler
from langchain.schema import AgentAction, AgentFinish

logger = logging.getLogger(__name__)


class ToolUsageCallback(BaseCallbackHandler):
    """Callback para rastrear o uso de tools pelo agente."""

    def __init__(self):
        self.tools_used: List[str] = []
        self.actions_taken: List[dict] = []

    def on_agent_action(self, action: AgentAction, **kwargs) -> None:
        """Chamado quando o agente decide usar uma tool."""
        tool_name = action.tool
        tool_input = action.tool_input
        self.tools_used.append(tool_name)
        self.actions_taken.append(
            {"tool": tool_name, "input": tool_input, "log": action.log}
        )
        logger.info(f"🔧 TOOL USADA: {tool_name} | Input: {tool_input}")

    def on_agent_finish(self, finish: AgentFinish, **kwargs) -> None:
        """Chamado quando o agente finaliza."""
        logger.info(f"Agente finalizou. Tools usadas: {len(self.tools_used)}")
        if self.tools_used:
            logger.info(f"Tools utilizadas: {', '.join(sorted(set(self.tools_used)))}")
        else:
            logger.info("Nenhuma tool foi utilizada - resposta direta do LLM")


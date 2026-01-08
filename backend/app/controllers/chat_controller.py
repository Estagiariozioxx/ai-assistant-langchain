from __future__ import annotations

import logging

from fastapi.responses import StreamingResponse

from app.schemas import ChatRequest
from app.services.chat_service import run_chat

logger = logging.getLogger(__name__)


class ChatController:
    """Controller responsável por orquestrar as requisições de chat."""

    @staticmethod
    async def handle_chat(req: ChatRequest) -> StreamingResponse:
        """Processa uma requisição de chat.
        
        Chama diretamente run_chat() e retorna a resposta completa.
        """
        logger.info("Endpoint /chat chamado")
        
        # Chama diretamente run_chat() e retorna a resposta
        result = await run_chat([m.model_dump() for m in req.messages])
        
        async def gen():
            yield result

        return StreamingResponse(gen(), media_type="text/plain; charset=utf-8")


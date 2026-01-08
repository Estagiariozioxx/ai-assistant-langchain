from __future__ import annotations

from fastapi import APIRouter

from app.schemas import ChatRequest, ChatResponse
from app.controllers.chat_controller import ChatController


router = APIRouter(prefix="/chat", tags=["chat"])


@router.post("")
async def chat(req: ChatRequest):
    """Endpoint para chat."""
    return await ChatController.handle_chat(req)


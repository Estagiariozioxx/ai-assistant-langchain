from __future__ import annotations

from pydantic import BaseModel, Field
from typing import Literal, List


Role = Literal["system", "user", "assistant"]


class ChatMessage(BaseModel):
    role: Role
    content: str = Field(min_length=1)


class ChatRequest(BaseModel):
    messages: List[ChatMessage]


class ChatResponse(BaseModel):
    route: Literal["MATH", "WEATHER", "CHAT"]
    reply: str
    used_tools: list[str] = []

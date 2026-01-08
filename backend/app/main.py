from __future__ import annotations

import logging
import sys

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.routes import chat as chat_routes

# Configuração de logging para exibir no console
logging.basicConfig(
    level=logging.INFO,
    format="%(message)s", 
    handlers=[
        logging.StreamHandler(sys.stdout)
    ],
    force=True  
)

logging.getLogger("uvicorn.access").setLevel(logging.WARNING)
logging.getLogger("uvicorn.error").setLevel(logging.INFO)

logger = logging.getLogger("app")
logger.setLevel(logging.INFO)
logger.info("🚀 Backend iniciado - Logging configurado")

app = FastAPI(title="Assistente IA (LangChain)")

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health():
    return {"ok": True}


app.include_router(chat_routes.router)

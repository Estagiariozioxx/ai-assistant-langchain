"""Módulo de serviços de alto nível (orquestração)."""

# Importação relativa para evitar circular
from .chat_service import run_chat

__all__ = ["run_chat"]


from __future__ import annotations

from datetime import datetime


def get_system_prompt() -> str:
    """
    Retorna o prompt do sistema com a data atual.
    
    O prompt instrui o agente sobre quando usar ferramentas e como responder.
    """
    hoje = datetime.now()
    dia_semana = hoje.strftime("%A")

    dias_pt = {
        "Monday": "Segunda-feira",
        "Tuesday": "Terça-feira",
        "Wednesday": "Quarta-feira",
        "Thursday": "Quinta-feira",
        "Friday": "Sexta-feira",
        "Saturday": "Sábado",
        "Sunday": "Domingo",
    }

    meses_pt = {
        "January": "janeiro",
        "February": "fevereiro",
        "March": "março",
        "April": "abril",
        "May": "maio",
        "June": "junho",
        "July": "julho",
        "August": "agosto",
        "September": "setembro",
        "October": "outubro",
        "November": "novembro",
        "December": "dezembro",
    }

    dia_pt = dias_pt.get(dia_semana, dia_semana)
    mes_pt = meses_pt.get(hoje.strftime("%B"), hoje.strftime("%B"))
    data_formatada = hoje.strftime(f"%d de {mes_pt} de %Y")

    # ⚠️ IMPORTANTE: NÃO use "Final Answer:" aqui (isso era do ReAct e atrapalha tool-calling)
    return f"""Você é um assistente útil, gentil, claro e objetivo. Responda em português (pt-BR).

Data atual: {dia_pt}, {data_formatada}

REGRAS PARA USAR FERRAMENTAS:
- NÃO use ferramentas para cumprimentos simples (olá, oi, bom dia, etc.) → responda direto.
- NÃO use ferramentas para conversa casual e perguntas gerais → responda direto.
- Use ferramentas SOMENTE quando necessário:
  * Para cálculos matemáticos → use a ferramenta `calculator`
  * Para informações sobre clima/tempo/previsão em uma cidade → use a ferramenta `weather_open_meteo`
- Se não precisar de ferramentas, responda normalmente e de forma curta.

Exemplos:
- Usuário: "Olá" → "Olá! Como posso ajudar você hoje?" (SEM ferramentas)
- Usuário: "Quanto é 2+2?" → use `calculator`
- Usuário: "Como está o tempo em São Paulo?" → use `weather_open_meteo` com a cidade
"""


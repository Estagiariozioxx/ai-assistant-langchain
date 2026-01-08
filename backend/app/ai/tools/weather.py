from __future__ import annotations

import httpx
from langchain.tools import tool


GEOCODE_URL = "https://geocoding-api.open-meteo.com/v1/search"
FORECAST_URL = "https://api.open-meteo.com/v1/forecast"


@tool("weather_open_meteo")
async def weather_open_meteo(city: str) -> str:
    """Obtém o clima atual (temperatura, vento, condição) para uma cidade via Open‑Meteo (sem API key).

    Use quando o usuário perguntar sobre tempo/clima/previsão em algum lugar.
    """
    async with httpx.AsyncClient(timeout=10.0) as client:
        geo = await client.get(GEOCODE_URL, params={"name": city, "count": 1, "language": "pt", "format": "json"})
        geo.raise_for_status()
        g = geo.json()
        if not g.get("results"):
            return f"Não encontrei a cidade '{city}'. Tente incluir estado/país (ex: 'Campinas, BR')."

        r0 = g["results"][0]
        lat, lon = r0["latitude"], r0["longitude"]
        resolved = f"{r0.get('name')}, {r0.get('admin1', '')} {r0.get('country_code', '')}".strip().replace("  ", " ")

        wx = await client.get(FORECAST_URL, params={
            "latitude": lat,
            "longitude": lon,
            "current_weather": True,
            "timezone": "auto",
        })
        wx.raise_for_status()
        w = wx.json().get("current_weather")
        if not w:
            return f"Consegui localizar {resolved}, mas não veio clima atual."

        temp = w.get("temperature")
        wind = w.get("windspeed")
        code = w.get("weathercode")
        return f"🌤️ Clima agora em {resolved}: {temp}°C, vento {wind} km/h, weathercode={code}."


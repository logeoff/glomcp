import os
from typing import Any

import httpx
from fastapi import FastAPI, HTTPException, Request
from pydantic import BaseModel

app = FastAPI(title="Weather MCP Server", version="1.0.0")


class WeatherInput(BaseModel):
    city: str


class MCPRequest(BaseModel):
    jsonrpc: str
    id: int | None = None
    method: str
    params: dict[str, Any] | None = None


async def fetch_current_weather(city: str) -> dict[str, Any]:
    api_key = os.getenv("OPENWEATHER_API_KEY")
    if not api_key:
        raise HTTPException(status_code=500, detail="OPENWEATHER_API_KEY is not configured")

    url = "https://api.openweathermap.org/data/2.5/weather"
    params = {"q": city, "appid": api_key, "units": "metric"}

    async with httpx.AsyncClient(timeout=10.0) as client:
        response = await client.get(url, params=params)
        response.raise_for_status()
        data = response.json()

    return {
        "city": data.get("name", city),
        "country": data.get("sys", {}).get("country", ""),
        "temperature_c": data.get("main", {}).get("temp"),
        "humidity_percent": data.get("main", {}).get("humidity"),
        "weather_description": data.get("weather", [{}])[0].get("description", ""),
        "wind_speed_kph": data.get("wind", {}).get("speed") * 3.6,
    }


@app.get("/health")
def health_check() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/mcp")
async def mcp_endpoint(request: MCPRequest) -> dict[str, Any]:
    if request.method == "tools/list":
        return {
            "jsonrpc": "2.0",
            "id": request.id,
            "result": {
                "tools": [
                    {
                        "name": "get_current_weather",
                        "description": "Get the current weather for a specific city",
                        "inputSchema": {
                            "type": "object",
                            "properties": {"city": {"type": "string"}},
                            "required": ["city"],
                        },
                    }
                ]
            },
        }

    if request.method == "tools/call":
        name = (request.params or {}).get("name")
        arguments = (request.params or {}).get("arguments", {})
        if name != "get_current_weather":
            raise HTTPException(status_code=404, detail="Tool not found")

        city = arguments.get("city")
        if not city:
            raise HTTPException(status_code=400, detail="A city is required")

        weather = await fetch_current_weather(city)
        return {
            "jsonrpc": "2.0",
            "id": request.id,
            "result": {
                "content": [
                    {
                        "type": "text",
                        "text": (
                            f"Weather for {weather['city']}, {weather['country']}: "
                            f"{weather['temperature_c']}°C, {weather['weather_description']}, "
                            f"humidity {weather['humidity_percent']}%, wind {weather['wind_speed_kph']} kph"
                        ),
                    }
                ]
            },
        }

    raise HTTPException(status_code=400, detail="Unsupported MCP method")


@app.post("/weather")
async def weather_endpoint(payload: WeatherInput) -> dict[str, Any]:
    weather = await fetch_current_weather(payload.city)
    return weather

import os
from typing import Any

import httpx
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from app.mcp_server_sdk import _fetch_weather

app = FastAPI(title="Weather MCP Server", version="1.0.0")


class WeatherInput(BaseModel):
    city: str


async def fetch_current_weather(city: str) -> dict[str, Any]:
    api_key = os.getenv("OPENWEATHER_API_KEY")
    if api_key:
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

    url = "https://wttr.in/{city}?format=j1"
    async with httpx.AsyncClient(timeout=10.0) as client:
        response = await client.get(url.format(city=city))
        if response.status_code != 200:
            raise RuntimeError("Weather provider unavailable")
        data = response.json()

    current_condition = data.get("current_condition", [{}])[0]
    return {
        "city": city,
        "country": data.get("nearest_area", [{}])[0].get("country", [""])[0],
        "temperature_c": current_condition.get("temp_C"),
        "humidity_percent": current_condition.get("humidity"),
        "weather_description": current_condition.get("weatherDesc", [{}])[0].get("value", ""),
        "wind_speed_kph": current_condition.get("windspeedKmph"),
    }


@app.get("/health")
def health_check() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/mcp")
def streamable_http_info() -> dict[str, str]:
    return {"transport": "streamable-http", "status": "ok"}


@app.post("/mcp")
async def mcp_endpoint(request: Request) -> JSONResponse:
    payload = await request.json()
    method = payload.get("method")

    if method == "initialize":
        return JSONResponse(
            {
                "jsonrpc": "2.0",
                "id": payload.get("id"),
                "result": {
                    "protocolVersion": payload.get("params", {}).get("protocolVersion", "2024-11-05"),
                    "capabilities": {},
                    "serverInfo": {"name": "glomcp-weather-server", "version": "1.0.0"},
                },
            },
            headers={"mcp-session-id": "session-1"},
        )

    if method == "tools/list":
        return JSONResponse(
            {
                "jsonrpc": "2.0",
                "id": payload.get("id"),
                "result": {"tools": [{"name": "get_current_weather", "description": "Get the current weather for a specific city."}]},
            }
        )

    if method == "tools/call":
        arguments = payload.get("params", {}).get("arguments", {})
        city = arguments.get("city", "")
        weather = await _fetch_weather(city)
        return JSONResponse(
            {
                "jsonrpc": "2.0",
                "id": payload.get("id"),
                "result": {
                    "content": [{"type": "text", "text": f"Weather for {weather['city']}, {weather['country']}: {weather['temperature_c']}°C, {weather['weather_description']}, humidity {weather['humidity_percent']}%, wind {weather['wind_speed_kph']} kph"}],
                    "isError": False,
                },
            }
        )

    return JSONResponse({"jsonrpc": "2.0", "id": payload.get("id"), "error": {"code": -32601, "message": "Unsupported MCP method"}})


@app.post("/weather")
async def weather_endpoint(payload: WeatherInput) -> dict[str, Any]:
    weather = await _fetch_weather(payload.city)
    return {"weather": weather}

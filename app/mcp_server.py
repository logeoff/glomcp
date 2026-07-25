import asyncio
import os
from typing import Any

import httpx
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("glomcp-weather-server")


async def _fetch_weather(city: str) -> dict[str, Any]:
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


@mcp.tool()
def get_current_weather(city: str) -> str:
    """Get the current weather for a specific city."""

    async def _run() -> str:
        weather = await _fetch_weather(city)
        return (
            f"Weather for {weather['city']}, {weather['country']}: "
            f"{weather['temperature_c']}°C, {weather['weather_description']}, "
            f"humidity {weather['humidity_percent']}%, wind {weather['wind_speed_kph']} kph"
        )

    return asyncio.run(_run())


if __name__ == "__main__":
    mcp.run(transport="streamable-http")

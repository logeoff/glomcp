from fastapi import FastAPI
from app.mcp_server import mcp
from pydantic import BaseModel

app = FastAPI(title="Weather MCP Server", version="1.0.0")


class WeatherInput(BaseModel):
    city: str


@app.get("/health")
def health_check() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/mcp")
def streamable_http_info() -> dict[str, str]:
    return {"transport": "streamable-http", "status": "ok"}


@app.post("/weather")
async def weather_endpoint(payload: WeatherInput) -> dict[str, object]:
    return mcp._tool_manager.call_tool("get_current_weather", {"city": payload.city})

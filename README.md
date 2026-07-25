# Weather MCP Server

This project provides a lightweight MCP-style API that can return the current weather for a city.

## Features
- Health endpoint: GET /health
- MCP transport metadata: GET /mcp
- MCP endpoint: POST /mcp
- Direct weather endpoint: POST /weather

## Environment
Set an API key for OpenWeather:

```bash
export OPENWEATHER_API_KEY=your_api_key_here
```

## Run locally

```bash
pip install -r requirements.txt
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

## Run with Docker

```bash
docker build -t weather-mcp-server .
docker run -p 8000:8000 -e OPENWEATHER_API_KEY=your_api_key_here weather-mcp-server
```

## Example requests

```bash
curl http://localhost:8000/health
```

```bash
curl http://localhost:8000/mcp
```

```bash
curl -X POST http://localhost:8000/mcp -H "Content-Type: application/json" -d '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2024-11-05","capabilities":{},"clientInfo":{"name":"demo-client","version":"1.0"}}}'
```

```bash
curl -X POST http://localhost:8000/weather -H "Content-Type: application/json" -d '{"city":"London"}'
```

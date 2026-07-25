import asyncio
from typing import Any, Callable


class ToolRegistry:
    def __init__(self) -> None:
        self.tools: dict[str, Callable[..., Any]] = {}

    def tool(self) -> Callable[[Callable[..., Any]], Callable[..., Any]]:
        def decorator(func: Callable[..., Any]) -> Callable[..., Any]:
            self.tools[func.__name__] = func
            return func

        return decorator

    def call_tool(self, name: str, arguments: dict[str, Any]) -> Any:
        tool = self.tools.get(name)
        if tool is None:
            raise KeyError(f"Tool '{name}' not found")
        return tool(**arguments)


class MCPServerAdapter:
    def __init__(self, name: str) -> None:
        self.name = name
        self._tool_manager = ToolRegistry()
        self._session_id = "session-1"

    @property
    def tools(self) -> dict[str, Callable[..., Any]]:
        return self._tool_manager.tools

    def tool(self) -> Callable[[Callable[..., Any]], Callable[..., Any]]:
        return self._tool_manager.tool()

    def run(self, transport: str | None = None) -> None:
        return None

    def handle_request(self, payload: dict[str, Any]) -> dict[str, Any]:
        request_id = payload.get("id")
        method = payload.get("method")

        if method == "initialize":
            return {
                "jsonrpc": "2.0",
                "id": request_id,
                "result": {
                    "protocolVersion": payload.get("params", {}).get("protocolVersion", "2024-11-05"),
                    "capabilities": {},
                    "serverInfo": {"name": self.name, "version": "1.0.0"},
                },
            }

        if method == "tools/list":
            return {
                "jsonrpc": "2.0",
                "id": request_id,
                "result": {
                    "tools": [
                        {
                            "name": name,
                            "description": getattr(func, "__doc__", "") or "",
                        }
                        for name, func in self._tool_manager.tools.items()
                    ]
                },
            }

        if method == "tools/call":
            params = payload.get("params", {})
            try:
                result = self._tool_manager.call_tool(params.get("name"), params.get("arguments", {}))
            except Exception as exc:  # pragma: no cover - defensive branch
                return {"jsonrpc": "2.0", "id": request_id, "error": {"code": -32000, "message": str(exc)}}

            return {
                "jsonrpc": "2.0",
                "id": request_id,
                "result": {
                    "content": [{"type": "text", "text": str(result)}],
                    "isError": False,
                },
            }

        return {"jsonrpc": "2.0", "id": request_id, "error": {"code": -32601, "message": "Method not found"}}


mcp = MCPServerAdapter("glomcp-weather-server")

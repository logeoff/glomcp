import json
import sys
import urllib.request

BASE_URL = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8000"


def post_json(path: str, payload: dict, session_id: str | None = None):
    data = json.dumps(payload).encode("utf-8")
    headers = {"Content-Type": "application/json"}
    if session_id:
        headers["mcp-session-id"] = session_id
    req = urllib.request.Request(BASE_URL + path, data=data, headers=headers, method="POST")
    with urllib.request.urlopen(req, timeout=20) as resp:
        body = resp.read().decode("utf-8")
        return resp.status, dict(resp.headers), json.loads(body)


if __name__ == "__main__":
    with urllib.request.urlopen(BASE_URL + "/mcp", timeout=20) as resp:
        info = json.loads(resp.read().decode("utf-8"))
    print("Transport info:", info)

    init_payload = {
        "jsonrpc": "2.0",
        "id": 1,
        "method": "initialize",
        "params": {
            "protocolVersion": "2024-11-05",
            "capabilities": {},
            "clientInfo": {"name": "demo-client", "version": "1.0"},
        },
    }
    status, headers, init_response = post_json("/mcp", init_payload)
    session_id = headers.get("mcp-session-id")
    print("Initialize status:", status)
    print("Session ID:", session_id)
    print("Initialize response:", init_response)

    list_payload = {"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}}
    status, _, list_response = post_json("/mcp", list_payload, session_id)
    print("Tools list status:", status)
    print("Tools list response:", list_response)

    call_payload = {
        "jsonrpc": "2.0",
        "id": 3,
        "method": "tools/call",
        "params": {"name": "get_current_weather", "arguments": {"city": "London"}},
    }
    status, _, call_response = post_json("/mcp", call_payload, session_id)
    print("Tool call status:", status)
    print("Tool call response:", call_response)

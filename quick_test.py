import json
import urllib.error
import urllib.request

BASE_URL = "http://127.0.0.1:8000"


def request(path: str, method: str = "GET", payload: dict | None = None) -> tuple[int, dict | str]:
    data = None
    headers = {}
    if payload is not None:
        data = json.dumps(payload).encode("utf-8")
        headers["Content-Type"] = "application/json"

    req = urllib.request.Request(BASE_URL + path, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=10) as response:
            body = response.read().decode("utf-8")
            try:
                return response.status, json.loads(body)
            except json.JSONDecodeError:
                return response.status, body
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        try:
            return exc.code, json.loads(body)
        except json.JSONDecodeError:
            return exc.code, body


if __name__ == "__main__":
    print("Checking /health...")
    status, body = request("/health")
    print(f"status={status} body={body}")

    print("Checking /mcp via GET...")
    status, body = request("/mcp", method="GET")
    print(f"status={status} body={body}")

    print("Checking /mcp via POST...")
    status, body = request(
        "/mcp",
        method="POST",
        payload={
            "jsonrpc": "2.0",
            "id": 1,
            "method": "initialize",
            "params": {
                "protocolVersion": "2024-11-05",
                "capabilities": {},
                "clientInfo": {"name": "quick-test", "version": "1.0"},
            },
        },
    )
    print(f"status={status} body={body}")

    print("Checking /weather...")
    status, body = request("/weather", method="POST", payload={"city": "London"})
    print(f"status={status} body={body}")

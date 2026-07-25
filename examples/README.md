# Streamable HTTP MCP client example

Run the example against the local server:

```bash
python examples/streamable_http_client.py http://127.0.0.1:8000
```

This sends an MCP initialize request, then tools/list and tools/call requests using the session header returned by the server.

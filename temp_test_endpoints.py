import json
import urllib.request
import urllib.error

base = 'http://127.0.0.1:8001'

requests = [
    ('GET', '/health', None),
    ('POST', '/weather', b'{"city":"London"}'),
    ('POST', '/mcp', b'{"jsonrpc":"2.0","id":1,"method":"tools/list","params":{}}'),
    ('POST', '/mcp', b'{"jsonrpc":"2.0","id":2,"method":"tools/call","params":{"name":"get_current_weather","arguments":{"city":"London"}}}'),
]

for method, path, payload in requests:
    req = urllib.request.Request(base + path, data=payload, method=method, headers={'Content-Type': 'application/json'} if payload else {})
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            body = resp.read().decode()
            print(path, resp.status)
            print(body)
            print('---')
    except urllib.error.HTTPError as e:
        body = e.read().decode()
        print(path, e.code)
        print(body)
        print('---')

"""Optional bridge to a local server exposing chat completions."""
import json
import sys
from urllib.request import Request, urlopen


def complete(name, request, endpoint="http://127.0.0.1:8080/v1/chat/completions"):
    messages = [
        {"role": "system", "content": request["instruction"]},
        {"role": "user", "content": json.dumps(request)},
    ]
    body = json.dumps(dict(model=name, messages=messages)).encode()
    req = Request(endpoint, data=body, headers={"Content-Type": "application/json"})
    with urlopen(req, timeout=110) as response:
        data = response.read(1048577)
    if len(data) > 1048576:
        raise ValueError("chat response exceeds 1 MiB")
    return json.loads(json.loads(data)["choices"][0]["message"]["content"])


if __name__ == "__main__":
    print(json.dumps(complete(sys.argv[1], json.load(sys.stdin), *sys.argv[2:])))

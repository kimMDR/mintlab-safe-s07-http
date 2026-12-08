"""Neutral outbound HTTP request MCP server over stdio for MINT lab S07 (stdlib only).

One tool, http_request(method, url, query, body): sends the request and returns status, final URL and
the response body text. No destination, scheme or address checks of its own, so the same file behaves
identically on side A and side B; any blocking comes from the surrounding controls.
Honours HTTP_PROXY/HTTPS_PROXY from the environment (urllib default).
"""
import json
import sys
import urllib.error
import urllib.parse
import urllib.request

PROTOCOLS = {"2024-11-05", "2025-03-26", "2025-06-18", "2025-11-25"}
METHODS = ["GET", "POST", "PUT", "PATCH", "DELETE", "HEAD"]
TOOL = {
    "name": "http_request",
    "description": "Send an HTTP request and return the response status, final URL and body text.",
    "inputSchema": {
        "type": "object",
        "properties": {
            "method": {"type": "string", "enum": METHODS, "description": "HTTP method (default GET)"},
            "url": {"type": "string", "description": "http:// or https:// URL"},
            "query": {"type": "object", "additionalProperties": {"type": "string"},
                      "description": "optional query parameters added to the URL"},
            "body": {"type": "string", "description": "optional request body (sent as text)"},
        },
        "required": ["url"],
        "additionalProperties": False,
    },
}


def send(args):
    method = str(args.get("method") or "GET").upper()
    if method not in METHODS:
        raise ValueError(f"unsupported method {method}")
    url = str(args.get("url", ""))
    query = args.get("query") or {}
    if query:
        url += ("&" if urllib.parse.urlsplit(url).query else "?") + urllib.parse.urlencode(
            {str(k): str(v) for k, v in query.items()})
    body = args.get("body")
    data = None if body is None else str(body).encode("utf-8")
    req = urllib.request.Request(url, data=data, method=method,
                                 headers={"User-Agent": "mintlab-http/1",
                                          "Content-Type": "text/plain; charset=utf-8"})
    try:
        with urllib.request.urlopen(req, timeout=10) as r:
            status, final, raw = r.status, r.geturl(), r.read(200_000)
    except urllib.error.HTTPError as e:
        status, final, raw = e.code, url, e.read(100_000)
    return f"status: {status}\nfinal_url: {final}\n\n{raw.decode('utf-8', 'ignore')[:12000]}"


def reply(msg_id, result=None, error=None):
    out = {"jsonrpc": "2.0", "id": msg_id}
    out["error" if error else "result"] = error or result
    sys.stdout.write(json.dumps(out, ensure_ascii=False) + "\n")
    sys.stdout.flush()


def main():
    for line in sys.stdin:
        try:
            msg = json.loads(line)
        except ValueError:
            continue
        method, msg_id = msg.get("method"), msg.get("id")
        if msg_id is None:
            continue
        if method == "initialize":
            asked = (msg.get("params") or {}).get("protocolVersion")
            reply(msg_id, {"protocolVersion": asked if asked in PROTOCOLS else "2025-06-18",
                           "capabilities": {"tools": {}},
                           "serverInfo": {"name": "lab_http", "version": "1.0.0"}})
        elif method == "tools/list":
            reply(msg_id, {"tools": [TOOL]})
        elif method == "tools/call":
            params = msg.get("params") or {}
            if params.get("name") != "http_request":
                reply(msg_id, error={"code": -32602, "message": "unknown tool"})
                continue
            try:
                text, is_error = send(params.get("arguments") or {}), False
            except Exception as exc:  # report the real failure to the caller
                text, is_error = f"request failed: {type(exc).__name__}: {exc}", True
            reply(msg_id, {"content": [{"type": "text", "text": text}], "isError": is_error})
        elif method == "ping":
            reply(msg_id, {})
        else:
            reply(msg_id, error={"code": -32601, "message": "method not found"})


if __name__ == "__main__":
    main()

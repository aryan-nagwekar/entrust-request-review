"""One read-only MCP tool over newline-delimited JSON-RPC on stdio."""
import json
import sys

SERVICES = {
    "access": {"queue": "identity-review", "fields": ["system", "reason"]},
    "report": {"queue": "reporting-review", "fields": ["dataset", "period"]},
}
TOOL = {
    "name": "get_service_catalog",
    "description": "Return the synthetic review queues and their required fields.",
    "inputSchema": {"type": "object", "properties": {}, "additionalProperties": False},
    "annotations": {"readOnlyHint": True},
}


def response(request):
    method = request["method"]
    if "id" not in request:
        return None
    envelope = {"jsonrpc": "2.0", "id": request["id"]}
    if method == "initialize":
        result = {
            "protocolVersion": "2025-06-18",
            "capabilities": {"tools": {}},
            "serverInfo": {"name": "request-review-catalog", "version": "1.0"},
        }
    elif method == "tools/list":
        result = {"tools": [TOOL]}
    elif method == "ping":
        result = {}
    elif method == "tools/call":
        params = request.get("params", {})
        if params.get("name") != TOOL["name"] or params.get("arguments", {}) != {}:
            return {**envelope, "error": {"code": -32602, "message": "Expected the catalog tool with no arguments."}}
        result = {"content": [{"type": "text", "text": json.dumps(SERVICES)}]}
    else:
        return {**envelope, "error": {"code": -32601, "message": "Method not found."}}
    return {**envelope, "result": result}


if __name__ == "__main__":
    for line in sys.stdin:
        try:
            reply = response(json.loads(line))
        except json.JSONDecodeError:
            reply = {"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": "Invalid JSON."}}
        except (TypeError, KeyError, AttributeError):
            reply = {"jsonrpc": "2.0", "id": None, "error": {"code": -32600, "message": "Invalid request."}}
        if reply is not None:
            print(json.dumps(reply), flush=True)

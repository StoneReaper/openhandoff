from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .core import load_context, pack_context, search_context, write_checkpoint


TOOLS = [
    {
        "name": "load_handoff",
        "description": "Load the current project handoff shared between coding agents.",
        "inputSchema": {"type": "object", "properties": {"path": {"type": "string", "default": ".context"}}},
    },
    {
        "name": "save_checkpoint",
        "description": "Save durable project decisions, TODOs, and notes for the next agent.",
        "inputSchema": {
            "type": "object",
            "required": ["title"],
            "properties": {
                "path": {"type": "string", "default": ".context"},
                "title": {"type": "string"},
                "decisions": {"type": "array", "items": {"type": "string"}},
                "todos": {"type": "array", "items": {"type": "string"}},
                "notes": {"type": "string"},
            },
        },
    },
    {
        "name": "search_handoff",
        "description": "Search decisions, TODOs, and notes in the current handoff.",
        "inputSchema": {
            "type": "object",
            "required": ["query"],
            "properties": {"path": {"type": "string", "default": ".context"}, "query": {"type": "string"}},
        },
    },
    {
        "name": "pack_context",
        "description": "Build a compact, task-focused context slice for the next agent.",
        "inputSchema": {
            "type": "object",
            "required": ["task"],
            "properties": {
                "path": {"type": "string", "default": ".context"},
                "task": {"type": "string"},
                "maxChars": {"type": "integer", "default": 6000},
            },
        },
    },
]


def _result(text: str) -> dict:
    return {"content": [{"type": "text", "text": text}]}


def handle(message: dict) -> dict | None:
    request_id = message.get("id")
    method = message.get("method", "")
    if request_id is None and method.startswith("notifications/"):
        return None
    if method == "initialize":
        result = {
            "protocolVersion": "2024-11-05",
            "capabilities": {"tools": {}},
            "serverInfo": {"name": "openhandoff", "version": "0.1.0"},
        }
    elif method == "ping":
        result = {}
    elif method == "tools/list":
        result = {"tools": TOOLS}
    elif method == "tools/call":
        params = message.get("params", {})
        name = params.get("name")
        args = params.get("arguments", {})
        root = Path(args.get("path", ".context"))
        try:
            if name == "load_handoff":
                result = _result(json.dumps(load_context(root), ensure_ascii=False, indent=2))
            elif name == "save_checkpoint":
                path = write_checkpoint(
                    root,
                    title=args["title"],
                    decisions=args.get("decisions", []),
                    todos=args.get("todos", []),
                    notes=args.get("notes", ""),
                )
                result = _result(f"Saved {path}")
            elif name == "search_handoff":
                result = _result("\n".join(search_context(root, args["query"])) or "No matches.")
            elif name == "pack_context":
                result = _result(json.dumps(pack_context(root, args["task"], args.get("maxChars", 6000)), ensure_ascii=False, indent=2))
            else:
                raise ValueError(f"Unknown tool: {name}")
        except (KeyError, FileNotFoundError, ValueError) as error:
            return {"jsonrpc": "2.0", "id": request_id, "error": {"code": -32602, "message": str(error)}}
    else:
        return {"jsonrpc": "2.0", "id": request_id, "error": {"code": -32601, "message": f"Unknown method: {method}"}}
    return {"jsonrpc": "2.0", "id": request_id, "result": result}


def serve(stdin=None, stdout=None) -> None:
    stdin = stdin or sys.stdin
    stdout = stdout or sys.stdout
    for line in stdin:
        if not line.strip():
            continue
        try:
            response = handle(json.loads(line))
        except ValueError as error:
            response = {"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": str(error)}}
        if response is not None:
            stdout.write(json.dumps(response, ensure_ascii=False) + "\n")
            stdout.flush()


def main() -> None:
    argparse.ArgumentParser(prog="openhandoff-mcp", description="OpenHandoff MCP server").parse_args()
    serve()

import json

from openhandoff.mcp import handle


def test_mcp_lists_tools():
    response = handle({"jsonrpc": "2.0", "id": 1, "method": "tools/list"})
    assert response["result"]["tools"]
    assert {tool["name"] for tool in response["result"]["tools"]} == {
        "load_handoff",
        "save_checkpoint",
        "search_handoff",
        "pack_context",
    }


def test_mcp_save_and_load(tmp_path):
    root = str(tmp_path / ".context")
    saved = handle(
        {
            "jsonrpc": "2.0",
            "id": 2,
            "method": "tools/call",
            "params": {"name": "save_checkpoint", "arguments": {"path": root, "title": "Demo", "todos": ["Ship it"]}},
        }
    )
    assert "Saved" in saved["result"]["content"][0]["text"]
    loaded = handle(
        {"jsonrpc": "2.0", "id": 3, "method": "tools/call", "params": {"name": "load_handoff", "arguments": {"path": root}}}
    )
    assert json.loads(loaded["result"]["content"][0]["text"])["title"] == "Demo"


def test_mcp_packs_relevant_context(tmp_path):
    root = str(tmp_path / ".context")
    handle({
        "jsonrpc": "2.0",
        "id": 4,
        "method": "tools/call",
        "params": {
            "name": "save_checkpoint",
            "arguments": {"path": root, "title": "Demo", "decisions": ["Use SQLite", "Use React"], "todos": ["Add MCP adapter", "Polish docs"]},
        },
    })
    packed = handle({
        "jsonrpc": "2.0",
        "id": 5,
        "method": "tools/call",
        "params": {"name": "pack_context", "arguments": {"path": root, "task": "MCP adapter"}},
    })
    assert "Add MCP adapter" in packed["result"]["content"][0]["text"]
    assert "Polish docs" not in packed["result"]["content"][0]["text"]

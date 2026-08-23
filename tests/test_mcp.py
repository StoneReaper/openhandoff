import json

from openhandoff.mcp import handle


def test_mcp_lists_tools():
    response = handle({"jsonrpc": "2.0", "id": 1, "method": "tools/list"})
    assert response["result"]["tools"]
    assert {tool["name"] for tool in response["result"]["tools"]} == {
        "load_handoff",
        "save_checkpoint",
        "search_handoff",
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

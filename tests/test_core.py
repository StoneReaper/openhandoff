import json

from openhandoff.core import load_context, write_checkpoint


def test_checkpoint_round_trip_and_redaction(tmp_path):
    write_checkpoint(
        tmp_path / ".context",
        title="Demo",
        decisions=["Use SQLite"],
        todos=["Add MCP adapter"],
        notes="token=super-secret-value",
    )
    payload = load_context(tmp_path / ".context")
    assert payload["decisions"] == ["Use SQLite"]
    assert payload["todos"] == ["Add MCP adapter"]
    assert "super-secret-value" not in payload["notes"]
    assert json.loads((tmp_path / ".context" / "context.json").read_text())["schema"] == "openhandoff/v1"

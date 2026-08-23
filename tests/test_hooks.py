import json

from openhandoff.hooks import capture_event


def test_hook_redacts_sensitive_fields(tmp_path):
    path = capture_event(tmp_path / ".context", {"token": "super-secret-value", "message": "done"})
    record = json.loads(path.read_text())
    assert record["event"]["token"] == "[REDACTED]"
    assert "super-secret-value" not in path.read_text()

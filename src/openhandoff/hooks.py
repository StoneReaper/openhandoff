from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

from .core import redact


def _redact_event(value: object) -> object:
    """Redact sensitive dictionary fields before serializing a hook event."""
    if isinstance(value, dict):
        cleaned = {}
        for key, item in value.items():
            if any(name in key.casefold() for name in ("api_key", "apikey", "token", "secret", "password")):
                cleaned[key] = "[REDACTED]"
            else:
                cleaned[key] = _redact_event(item)
        return cleaned
    if isinstance(value, list):
        return [_redact_event(item) for item in value]
    if isinstance(value, str):
        return redact(value)
    return value


def capture_event(root: Path, event: object) -> Path:
    root.mkdir(parents=True, exist_ok=True)
    path = root / "events.jsonl"
    record = {
        "captured_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "event": event,
    }
    with path.open("a", encoding="utf-8") as stream:
        stream.write(json.dumps(_redact_event(record), ensure_ascii=False) + "\n")
    return path


def main() -> None:
    parser = argparse.ArgumentParser(prog="openhandoff-hook", description="Capture Codex or Claude Code hook events")
    parser.add_argument("--path", default=".context")
    args = parser.parse_args()
    raw = sys.stdin.read().strip()
    if not raw:
        event: object = {"type": "hook", "message": "hook invoked"}
    else:
        try:
            event = json.loads(raw)
        except json.JSONDecodeError:
            event = {"type": "hook", "raw": raw}
    print(f"Captured {capture_event(Path(args.path), event)}")

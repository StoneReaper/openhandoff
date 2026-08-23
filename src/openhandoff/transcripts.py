from __future__ import annotations

import json
from pathlib import Path

from .core import write_checkpoint


def _content_text(content: object) -> str:
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        parts = []
        for item in content:
            if isinstance(item, str):
                parts.append(item)
            elif isinstance(item, dict):
                text = item.get("text") or item.get("input_text") or item.get("content")
                if isinstance(text, str):
                    parts.append(text)
        return "\n".join(parts)
    return ""


def _event_message(record: dict) -> tuple[str, str] | None:
    """Normalize common Codex and Claude Code JSONL message shapes."""
    if record.get("type") == "event_msg":
        payload = record.get("payload", {})
        event_type = payload.get("type")
        if event_type == "user_message":
            return "User", str(payload.get("message", ""))
        if event_type == "agent_message":
            return "Assistant", str(payload.get("message", ""))
    if record.get("type") == "response_item":
        payload = record.get("payload", {})
        if payload.get("type") == "message":
            role = payload.get("role")
            if role in {"user", "assistant"}:
                content = _content_text(payload.get("content", []))
                return ("User" if role == "user" else "Assistant", content)
    role = record.get("role") or record.get("type")
    if role in {"user", "assistant"}:
        message = record.get("message", record.get("content", ""))
        return ("User" if role == "user" else "Assistant", _content_text(message))
    return None


def read_transcript(path: Path) -> list[tuple[str, str]]:
    messages = []
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        try:
            event = _event_message(json.loads(line))
        except (ValueError, TypeError):
            continue
        if event and event[1].strip():
            messages.append((event[0], event[1].strip()))
    return messages


def import_transcript(path: Path, root: Path, title: str | None = None) -> Path:
    messages = read_transcript(path)
    title = title or path.stem.replace("-", " ").replace("_", " ").title()
    transcript = "\n\n".join(f"### {role}\n{text}" for role, text in messages[-40:])
    todos = []
    for _, text in messages:
        for line in text.splitlines():
            if any(marker in line.casefold() for marker in ("todo", "next step", "следующ", "нужно сделать")):
                todos.append(line.strip(" -*\t"))
    return write_checkpoint(root, title=title, decisions=[], todos=todos[-20:], notes=transcript)

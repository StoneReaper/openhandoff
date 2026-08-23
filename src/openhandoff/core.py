from __future__ import annotations

import json
import re
from collections.abc import Iterable
from pathlib import Path


SECRET_PATTERNS = [
    re.compile(r"(?i)((?:api[_-]?key|token|secret|password)\s*[:=]\s*)[^\s]+"),
    re.compile(r"\bghp_[A-Za-z0-9_]+\b"),
    re.compile(r"\bsk-[A-Za-z0-9_-]+\b"),
]


def redact(text: str) -> str:
    """Remove common credential-shaped values before a handoff leaves the machine."""
    text = SECRET_PATTERNS[0].sub(r"\1[REDACTED]", text)
    for pattern in SECRET_PATTERNS[1:]:
        text = pattern.sub("[REDACTED]", text)
    return text


def write_checkpoint(root: Path, *, title: str, decisions: list[str], todos: list[str], notes: str) -> Path:
    root.mkdir(parents=True, exist_ok=True)
    payload = {
        "schema": "openhandoff/v1",
        "title": title,
        "decisions": decisions,
        "todos": todos,
        "notes": redact(notes),
    }
    (root / "context.json").write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    markdown = [
        "---",
        "schema: openhandoff/v1",
        f"title: {json.dumps(title, ensure_ascii=False)}",
        "---",
        "",
        f"# {title}",
        "",
        "## Decisions",
        "",
        *(f"- {redact(item)}" for item in decisions),
        "",
        "## TODO",
        "",
        *(f"- [ ] {redact(item)}" for item in todos),
        "",
        "## Notes",
        "",
        redact(notes).strip(),
        "",
    ]
    path = root / "CONTEXT.md"
    path.write_text("\n".join(markdown), encoding="utf-8")
    return path


def load_context(root: Path) -> dict:
    path = root / "context.json"
    if not path.exists():
        raise FileNotFoundError(f"No handoff found at {path}")
    return json.loads(path.read_text(encoding="utf-8"))


def search_context(root: Path, query: str) -> list[str]:
    """Return matching lines from the human and machine handoff files."""
    needle = query.casefold().strip()
    if not needle:
        return []
    matches = []
    for path in (root / "CONTEXT.md", root / "context.json"):
        if not path.exists():
            continue
        for line_number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            if needle in line.casefold():
                matches.append(f"{path.name}:{line_number}: {line}")
    return matches


def _terms(task: str) -> list[str]:
    return [word.casefold() for word in re.findall(r"[\w-]{3,}", task, flags=re.UNICODE)]


def _ranked(lines: Iterable[str], terms: list[str]) -> list[str]:
    values = [line.strip() for line in lines if line.strip()]
    if not terms:
        return values
    scored = [(sum(term in value.casefold() for term in terms), index, value) for index, value in enumerate(values)]
    relevant = [value for score, _, value in sorted(scored, key=lambda item: (-item[0], item[1])) if score > 0]
    return relevant or values


def pack_context(root: Path, task: str, max_chars: int = 6000) -> dict:
    """Build a deterministic, task-focused context slice without an LLM call."""
    if max_chars < 128:
        raise ValueError("max_chars must be at least 128")
    context = load_context(root)
    terms = _terms(task)
    decisions = _ranked(context.get("decisions", []), terms)
    todos = _ranked(context.get("todos", []), terms)
    notes = _ranked(context.get("notes", "").splitlines(), terms)
    payload = {
        "schema": "openhandoff/pack/v1",
        "task": task,
        "title": context.get("title", "Project handoff"),
        "decisions": decisions,
        "todos": todos,
        "notes": "\n".join(notes),
    }
    while len(json.dumps(payload, ensure_ascii=False)) > max_chars and payload["notes"]:
        payload["notes"] = "\n".join(payload["notes"].splitlines()[:-1])
    while len(json.dumps(payload, ensure_ascii=False)) > max_chars and payload["todos"]:
        payload["todos"].pop()
    while len(json.dumps(payload, ensure_ascii=False)) > max_chars and payload["decisions"]:
        payload["decisions"].pop()
    for field in ("notes", "title", "task"):
        while len(json.dumps(payload, ensure_ascii=False)) > max_chars and payload[field]:
            excess = len(json.dumps(payload, ensure_ascii=False)) - max_chars
            payload[field] = payload[field][:-max(1, excess)]
    if len(json.dumps(payload, ensure_ascii=False)) > max_chars:
        raise ValueError("max_chars is too small for a packed context")
    return payload

from __future__ import annotations

import json
import re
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

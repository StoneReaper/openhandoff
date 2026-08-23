# OpenHandoff

Portable, local-first context handoffs between AI coding agents.

OpenHandoff keeps the durable project truth in two small files:

- `CONTEXT.md` for people and Obsidian;
- `context.json` for agents, MCP adapters, and automation.

The first MVP is deliberately boring and inspectable: no cloud account, no hidden database, and redaction happens before the handoff is written. Future adapters can read Codex, Claude Code, Cursor, and Windsurf transcripts without forcing a vendor-specific memory format.

## Quick start

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e .
openhandoff init .context --title "My project"
openhandoff capture .context \
  --title "My project" \
  --decision "Use SQLite" \
  --todo "Add the MCP adapter" \
  --notes "The next agent should run the test suite first."
openhandoff show .context
```

## Roadmap

1. Adapters for Codex/Claude/Cursor transcript formats.
2. Task-specific context packing with file and commit citations.
3. MCP server: `load_handoff`, `save_checkpoint`, `search_decisions`.
4. Obsidian and GitHub sync with secret scanning and review gates.

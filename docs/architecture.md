# Architecture

OpenHandoff keeps the durable handoff format deliberately small:

```text
agent or CLI -> redaction -> .context/context.json + .context/CONTEXT.md
                         \-> optional .context/events.jsonl
```

## Storage

- `context.json` is the machine-readable source for MCP and automation.
- `CONTEXT.md` is the human-readable view for reviews, editors, and Obsidian.
- `events.jsonl` is append-only hook output and is never required to load a handoff.

All three files are local. The core package has no network client and does not need a cloud account.

## Adapters

Transcript adapters normalize common Codex and Claude Code JSONL message shapes into a checkpoint. The MCP server exposes the same checkpoint operations over stdio, so an agent can use OpenHandoff without installing a second service.

`pack_context` ranks matching decisions, TODOs, and note lines using deterministic term matching. It applies a character budget after ranking, which makes the result reproducible and safe to pass between agents.

## Safety boundary

Redaction happens before checkpoint or event data is written. It catches common credential-shaped values, but it is not a perfect secret scanner. Users should still review a handoff before sharing it publicly.

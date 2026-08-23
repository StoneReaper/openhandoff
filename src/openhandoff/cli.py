from __future__ import annotations

import argparse
from pathlib import Path

from .core import load_context, pack_context, write_checkpoint
from .transcripts import import_transcript


def main() -> None:
    parser = argparse.ArgumentParser(prog="openhandoff", description="Portable context handoffs for AI coding agents")
    sub = parser.add_subparsers(dest="command", required=True)

    init = sub.add_parser("init", help="Create an empty handoff in a project")
    init.add_argument("path", nargs="?", default=".context")
    init.add_argument("--title", default="Project handoff")

    capture = sub.add_parser("capture", help="Write decisions, TODOs, and notes")
    capture.add_argument("path", nargs="?", default=".context")
    capture.add_argument("--title", required=True)
    capture.add_argument("--decision", action="append", default=[])
    capture.add_argument("--todo", action="append", default=[])
    capture.add_argument("--notes", default="")

    show = sub.add_parser("show", help="Print the machine-readable handoff")
    show.add_argument("path", nargs="?", default=".context")

    pack = sub.add_parser("pack", help="Build task-focused context for another agent")
    pack.add_argument("path", nargs="?", default=".context")
    pack.add_argument("--task", required=True)
    pack.add_argument("--max-chars", type=int, default=6000)

    transcript = sub.add_parser("import-transcript", help="Import a Codex or Claude Code JSONL transcript")
    transcript.add_argument("file")
    transcript.add_argument("path", nargs="?", default=".context")
    transcript.add_argument("--title")

    sub.add_parser("serve", help="Run the OpenHandoff MCP server over stdio")

    args = parser.parse_args()
    if args.command == "init":
        root = Path(args.path)
        path = write_checkpoint(root, title=args.title, decisions=[], todos=[], notes="")
        print(f"Created {path}")
    elif args.command == "capture":
        root = Path(args.path)
        path = write_checkpoint(root, title=args.title, decisions=args.decision, todos=args.todo, notes=args.notes)
        print(f"Captured {path}")
    elif args.command == "import-transcript":
        root = Path(args.path)
        path = import_transcript(Path(args.file), root, args.title)
        print(f"Imported {path}")
    elif args.command == "serve":
        from .mcp import serve

        serve()
    elif args.command == "pack":
        import json

        root = Path(args.path)
        print(json.dumps(pack_context(root, args.task, args.max_chars), ensure_ascii=False, indent=2))
    else:
        import json

        root = Path(args.path)
        print(json.dumps(load_context(root), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

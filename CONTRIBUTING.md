# Contributing to OpenHandoff

Thanks for helping make handoffs between coding agents safer and easier to inspect.

## Local setup

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -e '.[dev]'
python -m pytest -q
python -m compileall -q src tests
```

Please keep changes small and explain the user-facing behavior in the pull request. New formats should include a fixture or focused test, and anything that persists data must preserve the redaction boundary.

## Pull requests

- Describe the problem and the smallest useful solution.
- Include tests or a reproducible manual check.
- Avoid adding network calls, telemetry, or cloud dependencies to the core path.
- Never include credentials, private transcripts, or personal Obsidian data.

By contributing, you agree that your work is provided under the repository's MIT license.

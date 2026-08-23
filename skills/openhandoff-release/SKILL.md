---
name: openhandoff-release
description: Prepare a tested, documented, and reproducible OpenHandoff release without publishing or tagging until the user approves.
---

# OpenHandoff Release

Use this skill for version bumps, release candidates, changelog preparation, package builds, and GitHub release readiness.

## Release checklist

1. Inspect the working tree and recent history. Preserve unrelated user changes.
2. Decide the version from user intent and compatibility impact; do not invent a breaking-version bump.
3. Update the package version, changelog, citation metadata, and user-facing docs together.
4. Run the full local checks:

   ```bash
   python -m pytest -q
   python -m compileall -q src tests
   python -m build
   ```

5. Inspect the generated wheel and sdist contents. Confirm they contain source, license, and docs but no `.context`, credentials, private transcripts, or local paths.
6. Summarize the release notes, test evidence, and remaining risks. Ask for explicit approval before creating a tag, GitHub release, package upload, or push.

## Quality bar

- Release notes describe user-visible changes and migration impact.
- CI validates the same build path used for release artifacts.
- Security and contribution guidance remain discoverable.
- Do not inflate download, contributor, star, or dependency metrics.

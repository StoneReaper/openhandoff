---
name: openhandoff-privacy
description: Audit OpenHandoff context, transcripts, and event logs for secrets or private data before sharing or committing them.
---

# OpenHandoff Privacy

Use this skill whenever a handoff, transcript, `.context` directory, issue, pull request, or release artifact may leave the user's machine.

## Audit order

1. Identify the exact files in scope. Do not scan the user's entire home directory or Obsidian vault unless explicitly requested.
2. Inspect text and metadata for credential-shaped values: API keys, bearer tokens, passwords, private keys, cookies, webhook URLs, access codes, and personal contact data.
3. Run OpenHandoff's redaction path for generated data. Redaction reduces risk but is not proof of safety; manually review the final diff.
4. Check for private conversation content, internal paths, usernames, emails, customer data, and hidden files that do not belong in a public repository.
5. Report findings by severity and recommend the smallest safe remediation. Do not silently delete or overwrite source material.

## Safe handling

- Never echo a suspected secret in a response, log, commit message, or issue.
- Never upload private transcripts or Obsidian notes as evidence of project activity.
- Keep `.context/` and event logs ignored by Git unless a sanitized fixture is intentional.
- If a credential was exposed, recommend revocation/rotation before continuing.
- If a file cannot be made safe without losing meaning, stop and ask the user which portions may be shared.

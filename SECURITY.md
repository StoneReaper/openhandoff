# Security Policy

## Supported versions

Only the latest `main` branch and the latest published release receive security fixes while the project is in alpha.

## Reporting a vulnerability

Please use GitHub's private vulnerability reporting for this repository when available. If it is unavailable, open a minimal issue asking for a private contact path without including exploit details.

Do not paste credentials, private transcripts, or personal data into a public issue. The project is local-first, but users should still review `.context` files before sharing them.

## Design notes

OpenHandoff does not need network access for its core commands or MCP server. Redaction is a safety boundary, not a guarantee of perfect secret detection; review generated handoffs before publication.

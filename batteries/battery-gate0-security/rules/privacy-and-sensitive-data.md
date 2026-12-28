---
type: Rule
title: "Zero-Leakage Privacy and Sensitive Data Redaction Rule"
description: "Mandate strict redaction of PII, credentials, bot accounts, personal filesystem paths, and private pack tokens across public repositories and logs."
trigger: model_decision
globs: "**/*.env*, **/secrets/**, **/PUBLISH_ALLOWLIST.toml, **/*.md"
status: draft
tags: [rule, battery, security, privacy, zero-leakage]
generated: { by: "agent:w12-agents-skills-mcp", at: "2026-12-25T13:00:00Z" }
verified: []
stale_after: "2027-06-25"
---

# Rule: Zero-Leakage Privacy and Sensitive Data Redaction Rule (`battery-gate0-security`)

Mandate strict redaction of PII, credentials, bot accounts, personal filesystem paths, and private pack tokens across public repositories and logs.

1. **Mask All Credentials and PII:** Replace tokens, API keys, passwords, and private emails with `[REDACTED_*]` placeholders in outputs, logs, and fixtures.
2. **Keep Secrets Out of Git and Config Trees:** Store runtime secrets strictly in `0600` env files excluded from version control and publication allowlists.
3. **Strip Personal Paths and Private Pack Tokens:** Never embed local home-directory paths, private domain identifiers, or non-English Cyrillic strings in public repositories.
4. **Verify Five-Layer Firewall Before Release:** Pass `publish-audit --strict --require-allowlist --require-receipt` with zero findings prior to public tagging.

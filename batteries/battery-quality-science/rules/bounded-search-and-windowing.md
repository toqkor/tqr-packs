---
type: Rule
title: "Bounded Search Funnel and Read-Only Corpus Windowing Rule"
description: "Enforce bounded 4-step search funnels, 50-item result caps, 100-line read windows, and immutable read-only SQLite URI queries."
trigger: model_decision
globs: "**/search*.py, **/vaults/**/*.py, **/palace/**/*.py"
status: draft
tags: [rule, battery, quality, bounded-search, fts5]
generated: { by: "agent:w12-agents-skills-mcp", at: "2026-12-25T13:00:00Z" }
verified: []
stale_after: "2027-06-25"
---

# Rule: Bounded Search Funnel and Read-Only Corpus Windowing Rule (`battery-quality-science`)

Enforce bounded 4-step search funnels, 50-item result caps, 100-line read windows, and immutable read-only SQLite URI queries.

1. **Follow the Four-Step Search Funnel:** Check existence, count matches, list files, and read only targeted windows instead of dumping raw files.
2. **Cap Search and Read Windows:** Limit search result listings to <= 50 items and file inspection slices to concise focused ranges.
3. **Open Mounted Corpora Strictly Read-Only:** Connect to external SQLite/FTS5 indexes exclusively via `mode=ro&immutable=1` URIs with zero WAL/SHM creation.
4. **Sanitize User FTS5 Queries:** Tokenize and quote raw search input before executing `MATCH` queries to prevent syntax faults or injection.

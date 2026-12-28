---
type: Skill
name: git-cortex
title: "Git Cortex"
description: "Orchestrate TQR Git-Cortex orbital memory vaults, 6-stage statefuzz AGY lifecycle hooks, bilingual UK/EN ?mode=ro PPR recall, DMN/Llull creative tunnels, and bounded NREM sleep consolidation without polluting target git repositories."
status: draft
tags: [tqr, skill, battery-factory-flows]
generated: { by: "agent:tqr-pack-curator", at: "2026-12-25T22:30:00Z" }
verified: []
stale_after: "2027-06-25"
---

# Git-Cortex Orbital Memory & Lifecycle Hooks (`tqr cortex`)

Git-Cortex stores cross-session memory as bare Git reftable commits and notes inside an isolated TQR orbital hub (`~/.local/state/tqr/git_cortex/hub`, `0o700`, override via `TQR_CORTEX_DIR`) while querying a read-only SQLite sidecar (`?mode=ro`) in sub-15 ms.

## How-to Workflows

### 1. Classify a Workspace & Inspect Hub Status
```bash
tqr cortex status --json
```
`VaultRouter` routes any working directory into one of four isolated modes:
- `quarantined_domain` (`~/src/domain` or `is_ciso_quarantined("domain")`): blocks raw ingestion, enforces Gate-0 Rule 13 (`localhost`/RFC1918 block) and Rule 14 (canonical `/{Title}`, never `/wiki/`), permitting redacted breadcrumbs in orbital `domain/domain`.
- `standalone_scratch` (non-git dirs or `agy` `/brain/<conv>/scratch`): stores drawers in orbital `scratch/<conv_prefix>`.
- `project_orbital` (git repos without opt-in): stores drawers in orbital `project/<slug>`, leaving the target `.git` directory untouched.
- `native_in_repo`: activated strictly when `<repo>/.git/info/cortex_enabled` exists.

### 2. Sync 18 TQR Domains & Rebuild Instant Index
```bash
tqr cortex sync-tqr --json
tqr-hook build-index
```
Ingests all canonical wings, cross-wing Palace tunnel definitions, and local read-only vaults, rebuilds `cortex_cache.sqlite3` with 64-bit SimHash (`enable_qvec=True`), and seals an Operad `.opcap.json` + QUIPU/2.0 capsule.

### 3. Recall, Remember, Focus & Creative Tunnels
```bash
# Bilingual UK/EN + SimHash + 2-hop PPR recall (?mode=ro)
tqr cortex recall " '" --hops 2 --json

# Remember verified insight (Gate-0 + domain rules enforced)
tqr cortex remember --wing coding --room hooks --content "Use ?mode=ro for hot queries" --json

# Cowan 4-slot focus switch & creative cross-wing exploration
tqr cortex focus --slot 2 --wing science --json
tqr cortex creative --mode llull --wings coding,science --json

# Verify hook FSM & simulate a hook payload
tqr cortex hooks verify-fsm --trials 10000 --json
tqr cortex hooks simulate --event PreInvocation --payload-json '{"prompt":"architecture memory"}' --json

# Non-destructive MemPalace migration (?mode=ro keyset pagination) & Triad export/verify
tqr cortex migrate-mempalace --source ~/.mempalace --pii-policy redact --dry-run --json
tqr cortex triad export --wing okf --format quipu --json
tqr cortex triad verify --file /tmp/sample.quipu --json
```

## Reference Contract

| Surface | Entry / Symbol | Key Invariant |
| :--- | :--- | :--- |
| **Vault Router** | `vault_router.py` | 4-mode routing; target `.git` never mutated in orbital modes |
| **Hook Governor** | `hook_governor.py` | 6 valid `agy` events (`SessionStart`, `PreInvocation`, `PreToolUse`, `PostToolUse`, `PostInvocation`, `Stop`); `<= 8,000` chars |
| **Hook FSM** | `hook_fsm.yaml` | 18 states, 3 terminals, DAG-clean, `FSMOracle` critique-before-persist |
| **Fast Hook CLI** | `git_cortex_hook.py` | Pure-stdlib fast-skip path + fail-open `{}` on idle/corrupt state |
| **Primary Palace Store & KG** | `cortex_bridge.py` | `TQR_MEMORY_BACKEND="git-cortex"` default; static-SQL `?mode=ro` drawers + MemPalace-parity `list_triples`/`query_entity`/`timeline` |
| **Migrator & Triad Bridge** | `tqr_ingestor.py` | Keyset-paginated `?mode=ro` MemPalace migrator (`redact`/`quarantine_t3`) + `QUIPU/2.1`, `QLOOM/2.0`, `ContextCodec/4.0` codecs |
| **MCP Tools (6 Cortex)** | `palace_tools.py` | `tqr_cortex_recall` (Triad), `tqr_cortex_remember`, `tqr_cortex_focus`, `tqr_cortex_tunnel`, `tqr_cortex_kg`, `tqr_cortex_triad` |
| **Full Architecture** | `GIT_CORTEX_MEMORY_HOOKS.md` | 6-stage contracts, `PreToolUse` deny/ask guards, NREM lock protocol, cutover guide, `v0.3.1` capabilities |
| **ExpeL Ratchets** | `EXP-110`, `EXP-111`, `EXP-112`, `EXP-113` | Adversarial arena topologies, FTS5 `bm25()` + `VmHWM`, scoped `mutmut` + Rust parity, `statefuzz` + `DOU-62577` |

---
name: symlease
description: "Coordinate parallel agent code edits via AST symbol signature hashing and Cahill SSI rw-antidependency SQLite-WAL leases."
---

# Skill: SymLease AST-Symbol Concurrency Coordinator (`symlease`)

Use `tqr_domain_coding.symlease` when multiple coding agents inspect or edit modules concurrently without cloning full worktrees.

SymLease separates public AST symbol signature fingerprints (`module:QualName@sig_sha256`) from implementation body hashes. Body-only edits that preserve public signatures run concurrently with active readers (`BODY_ONLY_PARALLEL`), while write-write collisions, signature breaks, or Cahill Serializable Snapshot Isolation (`rw-antidependency`) cycles fail closed with `@@CONFLICT` directives before disk writes.

## Quick Execution

```bash
tqr coding symlease --action signatures --path src/app.py --json
tqr coding symlease --action delta --before old.py --after new.py --json
tqr coding symlease --action status --json
```

## MCP Tool (`coding_symlease`)

- `coding_symlease(action="signatures", source="...", module_name="app")`
- `coding_symlease(action="delta", before_source="...", after_source="...", module_name="app")`
- `coding_symlease(action="acquire", agent_id="agent-a", write_body_symbols=["app:compute"])`
- `coding_symlease(action="verify_edit", agent_id="agent-a", before_source="...", after_source="...")`
- `coding_symlease(action="cycles")` / `coding_symlease(action="release", agent_id="agent-a")`

## Concurrency Invariants

1. Allow `read` + `write_body` parallelism when `sig_sha256` remains unchanged.
2. Reject `write_body` / `write_sig` overlap on the same symbol (`WAW_SYMBOL_COLLISION`).
3. Detect closed `reader --rw--> writer` cycles via 3-color DFS (`SSI_DANGEROUS_CYCLE`).
4. Verify concrete edits against held leases before committing (`LEASE_ESCALATION_REQUIRED`).

# Prompt Templates (`forge-portfolio-conveyor`)

Use these templates to launch the full 7-block conveyor, targeted waves, or `/swarm` runs without rewriting boilerplate.

## 1. One-Line Slash-Command Variants

### Full Conveyor (Default)
```text
/swarm /forge-portfolio-conveyor tracks=all api=http://<bind_host>:8001 promote=git-cortex,pulse-spine,undo-fix-gate privacy=.git/info/exclude push_gate=WAITING_HUMAN sync_profile=true
```

### Audit-Only Dry Run (Zero Mutations)
```text
/swarm /forge-portfolio-conveyor tracks=oss,prototypes,pack api=http://<bind_host>:8001 mode=audit-only privacy_check=strict push_gate=DRY_RUN sync_profile=false
```

### Promotion & Profile Sync Only
```text
/swarm /forge-portfolio-conveyor tracks=oss,prototypes promote=git-cortex,pulse-spine,undo-fix-gate zero_internal_leak=strict sync_profile=true push_gate=WAITING_HUMAN
```

## 2. Subagent Wave Brief Templates (Bernstein-Disjoint)

### Wave A — Enterprise Hub & Forge Governance
```text
Own: HTTP calls to http://<bind_host>:8001 (Enterprise Hub + Forge) and SDD specs/plans.
Do NOT touch: repository source files or .git/info/exclude.
Tasks:
1. Verify GET /health and read /api-reference.
2. Convene obeya_standup, council_of_experts, trade_union_assembly.
3. Open labor vacancies, quadratic marketplace projects, Jira epic/waves, and Forge issues.
Done: Return exact Jira IDs, Marketplace IDs, Forge Issue IDs, and plan_fuzz result.
```

### Wave B — `.factory/` Privacy Firewall & `ship.sh` Guard
```text
Own: <repo>/.git/info/exclude, tqr/forge/contracts.py, tqr/forge/git_staging.py, portfolio auditor, ~/src/projects/ship.sh.
Do NOT touch: tracked repo files in ~/src/projects/* except ship.sh.
Tasks:
1. Append .factory/ and .factory to .git/info/exclude across all repos; verify git ls-files .factory == 0.
2. Enforce LOCAL_ONLY_PRIVATE_SLUGS and fail-closed .factory/ staging rejection.
3. Run pytest and ruff check on modified tqr modules.
Done: Return repo exclude count, ls-files verification, and test output.
```

### Wave C — OSS Promotion & 4-Surface Profile Sync
```text
Own: Promotion candidate repos, ~/src/pack/README.md, ~/src/maintainer.github.io/assets/js/catalog.js.
Do NOT touch: private slugs in LOCAL_ONLY_PRIVATE_SLUGS.
Tasks:
1. Run Zero-Internal-Leak Check (git grep) and test/lint gates on promotion candidates.
2. Reconcile 4-surface parity (local <-> gh repo list <-> README.md <-> catalog.js/#ai-lab).
3. Halt at WAITING_HUMAN before git push or gh release create.
Done: Return leak-check status, parity diff, and release readiness report.
```

## 3. Loopback `:8001` JSON Payload Snippets

```json
// POST /api/v1/enterprise/hub/meetings/convene
{"meeting_type": "obeya_standup", "topic": "Forge & Portfolio Conveyor Wave Kickoff"}

// POST /api/v1/enterprise/hub/marketplace/projects
{"title": "OSS Promotion & Leak Gate", "voting_method": "quadratic", "budget_syn": 500}

// POST /api/v1/forge/issues
{"repo_slug": "tqr", "title": "Enforce .factory/ .git/info/exclude firewall", "kind": "security", "priority": "high"}
```

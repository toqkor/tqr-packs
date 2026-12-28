---
type: Reference
title: "Forge 2027 Factory Bridge, Actions CI, Dependabot, Git Reconciler, 7-Page AST Wiki & Kanban Agent Dispatch"
description: "L3 domain:software_factory engineering blueprint for ForgeFactoryAgentBridge, WSL/Docker/GPU Forge Actions, offline Dependabot PRs, 3-signal Git-to-Forge reconciliation, 7-page Static-AST Consultation Wiki synthesis (1,071 pages), and Lean Kanban agent_brief_md dispatch."
tags: [tqr, software_factory, forge, forge_bridge, forge_actions, dependabot, git_reconciler, wiki_generator, kanban, agent_brief]
status: stable
generated: { by: "agent:doc-learn-author", at: "2026-12-18T12:12:00Z" }
verified: []
stale_after: "2027-06-18"
x-tqr-version: "2027.01.05"
x-tqr-domain: "software_factory"
x-tqr-ccm-layer: "L3"
---

# Forge 2027 Factory Bridge, Actions CI, Dependabot, Git Reconciler & Consultation Wiki (`L3`)

This `domain:software_factory` L3 blueprint specifies the deterministic execution contracts connecting TQR Local Forge (`tqr.forge`) with the Design Bureau and Industrial Conveyor (`tqr.factory`). For the full UI route map, Primer design tokens, Cloudflare Level-5 (`18/18`) discovery surface, and `44 + 13` test matrix, consult the L2 Master Guide: [`docs/FORGE_2027_PLATFORM_ARCHITECTURE.md`](../../../docs/FORGE_2027_PLATFORM_ARCHITECTURE.md).

---

## 1. `ForgeFactoryAgentBridge` & Lean Kanban `agent_brief_md` Dispatch

**Module:** [`src/tqr/factory/forge_bridge.py`](../../../src/tqr/factory/forge_bridge.py) (paired with [`src/tqr/forge/db_extensions.py`](../../../src/tqr/forge/db_extensions.py) and [`src/tqr/forge/db.py`](../../../src/tqr/forge/db.py))

1. **Mandatory `domain:software_factory` Task Intake (`AC-2`):**
   - Every task, issue template (`11` templates in `_TEMPLATE_ROUTING_DEFAULTS`), or agent run initiated from `#forge/repos` classifies the target repository via `DesignBureau.classify_repo()` (`ARCHETYPES`), evaluates `IlluminationLevel` (`light`, `dim`, `dark`) and `BackpressureGate` (`CONWIP`), enforces `UnbundledPRControl` + `SENSITIVE_PATH_GLOBS`, and clamps `ONE_WAY_DOOR` transitions (`release`, `security`, tag pushes, destructive mutations) to `WAITING_HUMAN`.
   - Backward-compatible methods (`claim_ticket`, `open_local_pr_for_ticket`, `attach_gate_report`, `move_card`) open/close SQLite WAL connections strictly per call (`0` leaked FDs).
2. **BSSN Lean Kanban Ticket Bundle & `agent_brief_md` (`AC-19`):**
   - `forge_kanban_cards` adds 4 lean operational columns (`description`, `agent_context`, `labels_json`, `spec_ref`) paired with `forge_kanban_comments` (`author`, `body`, `agent_directive` flag; `comments_count` aggregated in `list_kanban_cards()` via a single `GROUP BY card_id` query with zero N+1 selects).
   - `ForgeDatabase.get_kanban_ticket_bundle(card_id)` and `ForgeFactoryAgentBridge.get_ticket_agent_context(card_or_issue_id)` synthesize a deterministic Markdown brief (`agent_brief_md`) combining ticket metadata (`column`, `priority`, `owner`, `repo_slug`, `spec_ref`, `labels`), task `description`, pinned `agent_context` directives, and chronological issue + ticket `agent_directive` comments.
   - **Consumption Surfaces:**
     - `GET /api/v1/forge/kanban/cards/{card_id}` -> JSON (`agent_brief_md` field) or `Accept: text/markdown` (`text/markdown; charset=utf-8`).
     - `POST /api/v1/forge/kanban/cards/{card_id}/dispatch` -> moves card to `in_progress` (respecting `_check_wip_limit()` only on actual column changes), records `agent_dispatched` with `agent_brief_md`, and enriches `ForgeFactoryAgentBridge.claim_ticket()` with `agent_directives` + `agent_brief_md`.
     - MCP `tqr_forge` actions: `get_kanban_ticket`, `update_kanban_ticket`, `add_kanban_comment`, `dispatch_kanban_ticket` (`len(TOOL_REGISTRY) == 95` preserved).

---

## 2. Capability-Probed Forge Actions CI (`forge_actions.py`)

**Module:** [`src/tqr/factory/forge_actions.py`](../../../src/tqr/factory/forge_actions.py) (`AC-8`)

- **Workflow Sources:** Parses `.github/workflows/*.yml`, `.tqr/workflows/*.yml`, and 4 built-in factory pipelines (`factory-ci-lint`, `factory-pytest-gate`, `factory-security-gate0`, `factory-container-smoke`).
- **4 Runner Profiles (`RUNNER_PROFILES`):**
  1. `wsl-isolated`: Ephemeral local git worktree execution (`shell=False`, `_STEP_TIMEOUT_SEC = 30`).
  2. `wsl-gpu`: Requires live `nvidia-smi` probe (`_PROBE_TIMEOUT_SEC = 2`); fails closed if GPU runtime is absent.
  3. `docker-cpu`: Air-gapped container execution (`--network=none`) gated by `docker info` daemon probe.
  4. `docker-gpu`: Container + NVIDIA CDI/GPU capability probe.
- **Fail-Closed Verdict Contract:** Missing container daemons or GPU devices NEVER mock green `PASSED`; runs record `GateRunStatus.NOT_RUN` or `GateRunStatus.FAILED` in `forge_action_runs` with `redact_secrets()` applied to `logs_text` (`[REDACTED_SECRET]`).

---

## 3. Offline Deterministic Dependabot Engine (`dependabot.py`)

**Module:** [`src/tqr/factory/dependabot.py`](../../../src/tqr/factory/dependabot.py) (`AC-14`)

- **Manifest Parsers (Zero Network Calls):** Inspects `pyproject.toml`, `requirements*.txt`, `uv.lock`, `Cargo.toml`, `Cargo.lock`, `package.json`, and `package-lock.json` against `BASELINE_ADVISORIES` (`pip`, `cargo`, `npm`), ranking findings across `critical`, `high`, `medium`, and `low` in `forge_dependabot_alerts`.
- **Isolated Worktree PR Creation (`dependabot_create_pr`):**
  - Enforces `assert_not_quarantined(slug)` (`editorial_corpus` -> HTTP `403`) and blocks remote push egress on `LOCAL_ONLY_PRIVATE_SLUGS`.
  - Creates branch `dependabot/<ecosystem>/<pkg>` in a temporary worktree, patches the version constraint safely (`resolve_safe_subpath`, `validate_git_ref`), commits as `Forge Dependabot <agent:forge-dependabot@tqr.local>`, and opens a `dependency`-templated Forge Issue + PR routed through `ForgeFactoryAgentBridge`.

---

## 4. 3-Signal Offline Git-to-Forge Reconciler (`git_reconciler.py`)

**Module:** [`src/tqr/forge/git_reconciler.py`](../../../src/tqr/forge/git_reconciler.py) (`AC-17`)

When branches are merged or squash-committed via CLI `git` outside the Forge UI, `reconcile_forge_lifecycle_with_git(db, repo_slug=...)` (`POST /api/v1/forge/reconcile`, automatic hook inside `POST /api/v1/forge/repos/refresh`, and MCP `tqr_forge` `action="reconcile_git"`) reconciles active PRs (`open`, `approved`, `changes_requested`, `vetoed`) using three offline strategies:

1. **`git_ancestry`:** Resolves `source_branch` and `target_branch` (`refs/heads/*`, `refs/remotes/origin/*`) and verifies `git merge-base --is-ancestor <source> <target>` (with distinct branch tip SHAs or unique commit confirmation).
2. **`commit_subject_match`:** Scans `git log -n 150` on the target/default branch for `(#<pr_number>)` suffix, exact normalized subject match, or matching Conventional Commit prefix (`docs(eloquence)` canonicalized with `docs(text)`) with `>= 0.45` token containment and `>= 4` shared tokens.
3. **`kanban_done`:** Cascades `approved` PRs whose linked Kanban card has already transitioned to `done`.

**Lifecycle Cascade & Sandbox Guard:**
- Transitions matched PRs via `db.merge_pr()` (`status = "merged"`, recording real `merged_sha`), closes `linked_issue_id` plus any Kanban-linked `issue_id`, and moves linked Kanban cards to `done` ( mirroring `move_kanban_card(..., "done")` -> linked issue `closed`).
- `_resolve_repo_for_reconcile()` enforces `assert_not_quarantined()` at every hop and probes `~/src/forks/<slug>` **only** when `os.environ.get("TQR_PROJECTS_ROOT", "").strip() == ""` so isolated `tmp_path` test suites never touch workstation forks (`EXP-108`).

---

## 5. 7-Page Static-AST Consultation Wiki Synthesizer (`wiki_generator.py`)

**Module:** [`src/tqr/forge/wiki_generator.py`](../../../src/tqr/forge/wiki_generator.py) (`AC-18`)

- **Public Entrypoints:** `WIKI_PAGE_SLUGS` (`01-home` .. `07-roadmap-history-and-governance`), `synthesize_repo_wiki_pages(repo, db)`, `sync_repo_wiki(db, repo, overwrite_human=False)`, `sync_all_repos_wiki(db, overwrite_human=False)`.
- **Bounded Static Extraction (153 Repos -> 1,071 Pages):**
  - Calls `assert_not_quarantined(slug, repo_path)` before touching disk.
  - Excludes `.env*`, `*secret*`, `*token*`, `*credential*`, `*.pem`, `*.key`, and `.git/` internals (`_is_forbidden_rel_path`), skips heavy build/cache trees (`_SKIP_DIR_NAMES`), bounds git subprocesses to `timeout=2s`, caps AST parsing to `<= 45` `.py` files, `<= 15` `.rs` files, and `<= 10` `.ipynb` notebooks (`<= 128 KB` per file), and scrubs any token pattern via `scrub_secrets()` -> `[REDACTED_SECRET]`.
  - Cross-links internal routes exclusively with `#forge/repos/<slug>/...` hashes (preserving the UI zero-`http://`/`https://` invariant) and embeds active Kanban `agent_context` directives into `07-roadmap-history-and-governance`.
- **Idempotent Batch Storage & Negotiation:**
  - `ForgeDatabase.upsert_wiki_pages_batch()` writes all 7 pages in a single SQLite transaction, preserves `author LIKE 'human:%'` pages unless `overwrite_human=True`, skips no-op revision/timestamp bumps when `(title, body_md)` is unchanged, updates FTS5 (`entity_type='wiki'`), and advances top-level `wiki_count` / `wiki_updated_at` in `get_live_state_cursor()` without altering legacy `totals.keys()` or `max_ts.keys()`.
  - `GET /api/v1/forge/repos/{slug}/wiki` defaults to `auto_seed=False` (UI passes `?auto_seed=true`); `GET /api/v1/forge/repos/{slug}/wiki/{page_slug}` supports `Accept: text/markdown`; `create_repo`, `clone_repo`, and `fork_repo` auto-seed all 7 pages on creation.

---

## 6. Linked Specifications, Plans & Verification Suites
- **L2 Master Architecture:** `docs/FORGE_2027_PLATFORM_ARCHITECTURE.md`
- **SDD Spec (`AC-1..AC-19`):** `docs/specs/forge-2027-platform-upgrade.md`
- **SDD Plan & StateFuzz FSM:** `docs/plans/forge-2027-platform-upgrade.md`
- **Verification Suites:** `test_forge_2027_factory_actions_dependabot.py` · `test_forge_2027_button_interactions_and_sse.py` · `test_forge_2027_deep_links_reconcile_and_wiki.py`

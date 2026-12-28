---
type: Skill
name: forge-portfolio-conveyor
title: "Forge Portfolio Conveyor"
description: "Run the 7-block TQR Forge and multi-track portfolio maintenance conveyor across Enterprise Hub, Forge staging/PRs, OSS promotion gates, .factory/ privacy firewalls, ~/src/projects shipping, and profile parity sync. Do NOT trigger when editing a single domain encyclopedia article "
status: draft
tags: [tqr, skill, battery-factory-flows]
generated: { by: "agent:tqr-pack-curator", at: "2026-12-25T22:30:00Z" }
verified: []
stale_after: "2027-06-25"
---

# Skill: Forge & Portfolio Maintenance Conveyor (`forge-portfolio-conveyor`)

**BLUF:** Execute recurring multi-repository maintenance across `tqr`, `oss`, `prototypes`, `domain`, `heritage`, and `hub` tracks through seven ordered blocks. Every run enforces the `.factory/` local exclude firewall, blocks internal leaks before OSS promotion, and halts at `WAITING_HUMAN` before remote pushes unless `ship.sh` is explicitly authorized.

## Concept Contract

```yaml
routing:
  when:
    - forge-portfolio-conveyor
    - portfolio-maintenance
    - forge-conveyor
    - oss-promotion-gate
    - factory-privacy-firewall
    - ai-lab-sync
  reads:
    - domains/software_factory/runbooks/forge-portfolio-maintenance-prompt.md
    - skills/forge-portfolio-conveyor/references/prompt_templates.md
    - skills/forge-portfolio-conveyor/references/privacy_and_release_gates.md
  never_load:
    - okf/ccm-playbook.md
  tools: [run_command, read_file, write_file, edit_file, invoke_subagent]
  artifact: optional
```

## 1. Seven-Block Execution Workflow (How-To)

Run these blocks in order. If a block fails a gate, fix the blocker or quarantine the failing repository before moving forward.

1. **Block 1 — Context & `:8001/api-reference`:**
   - Check `http://127.0.0.1:8001/health`. If down, start `tqr serve --host 127.0.0.1 --port 8001` detached.
   - Read `http://127.0.0.1:8001/api-reference` and `/openapi.json`.
   - Run `tqr doctor`, `tqr maintain --mode full --json`, `tqr domain validate`, and `tqr portfolio audit --track all --offline --json`.
2. **Block 2 — Enterprise Hub, SYN Economy, 360° Hiring & Marketplace:**
   - Inspect organization, domain-OS v49.0, and SYN accounting via `tqr enterprise`.
   - Convene `obeya_standup`, `council_of_experts`, and `trade_union_assembly` at `POST /api/v1/enterprise/hub/meetings/convene`.
   - Post and claim labor vacancies (`/labor/vacancies`, `/claim`), run quadratic marketplace projects (`/marketplace/projects`, `/bids`, `/votes`, `/adjudicate`), create Jira issues (`/jira/issues`), and log kickoff in `#corp` Live Chat.
3. **Block 3 — Forge Issues & Staging PR Conveyor:**
   - Refresh discovery (`POST /api/v1/forge/repos/refresh`) and open tracked Forge Issues (`POST /api/v1/forge/issues`).
   - For each modified repository, run `staging/status` -> `staging/stage` -> `staging/commit`, open a local PR (`POST /api/v1/forge/pulls`), run council review (`/council` and `/review`), and reconcile Kanban (`POST /api/v1/forge/reconcile`).
4. **Block 4 — OSS & Prototype Promotion Gate (`forge-release-conveyor` v2.3):**
   - Delegate package promotion directly to `initiate_forge_release.py batch-run` (runs `prepare-bump`, Rust release build + `_bin/` sync before `pytest`, `ruff`, `audit_package_delta`, wheel build, Two-Tier Egress Perimeter, sterile RC verification, and 7-view TQR OS sync).
   - Block any slug in `LOCAL_ONLY_PRIVATE_SLUGS` (`private-citeguard`, `private-citation-verifier`, `tqr`, `tqr-engine`, `tqr-core`, `local-vault`) from public exposure (`LOCAL_SEALED` only); quarantined private packs stay hard-blocked (`QUARANTINED_BLOCKED`).
   - If a legacy public repo reports `egress_history_clean == false`, require Founder-authorized `initiate_forge_release.py scrub-history --package <slug> --json` (`head_blob_oids`-protected `git-filter-repo`) before publication.
5. **Block 5 — Privacy & `.factory/` Anti-GitHub Firewall:**
   - Append `.factory/` and `.factory` only to `<repo>/.git/info/exclude` across all repositories (automated by `prepare-bump`).
   - Never add `.factory/` to public `.gitignore` and never stage or commit `.factory/` files (`git ls-files .factory` must return zero files).
   - Verify fail-closed guards in `git_staging.py`, `egress_perimeter.py`, `tqr portfolio` (`cache_leaks`), and `~/src/projects/ship.sh`.
6. **Block 6 — Smooth Staging -> Forge -> GitHub Publication (`publish-release` / `batch-publish`):**
   - Inspect `initiate_forge_release.py batch-status --json` and the 5-part PR #211/#216 Review Dossier in `#view=factory`.
   - Halt at `ONE_WAY_DOOR` (`WAITING_HUMAN_TAGS_AND_PUSH`) until explicit Founder authorization.
   - Once authorized, run `initiate_forge_release.py publish-release --package <slug>` (or `batch-publish --packages ...`) to execute idempotent `-c tag.gpgSign=false` tagging, resilient remote push + `gh release create`, `POST /api/v1/forge/repos/{slug}/releases/{ref}/publish` (`draft=false`, closes linked issues/Kanban), and Factory completion (`ORBIT_RELEASED` / `LOCAL_SEALED`).
7. **Block 7 — `maintainer/README.md` & `maintainer.github.io/#ai-lab` Sync:**
   - Reconcile 4-surface parity: local repos <-> `gh repo list` <-> `maintainer/README.md` <-> `maintainer.github.io/assets/js/catalog.js` and `#ai-lab`.
   - Sync GitHub repo descriptions and topics without exposing any private slug.

## 2. `tqr` CLI & `:8001` API Reference

Use direct binary paths (`BypassSandbox: true` for `tqr` and `python3`). Never use `python -c` or shell pipe chains.

```bash
# 1. Health, maintain, domain, and portfolio diagnostics
tqr doctor
tqr maintain --mode full --json
tqr gate0 --json
tqr portfolio audit --track all --offline --json

# 2. Enterprise Hub & Forge CLI checks
tqr enterprise org
tqr status --json
tqr enterprise accounting
tqr forge repos
tqr forge issues
tqr gate0 --json
```

| Surface | Method & Endpoint (`http://127.0.0.1:8001`) | Purpose |
| :--- | :--- | :--- |
| **Discovery** | `GET /health`, `GET /api-reference`, `GET /v1/registry/summary` | Server health, API docs, and registry counts |
| **Enterprise** | `GET /api/v1/enterprise/hub/profiles`, `POST .../meetings/convene` | 360° profiles and council meetings |
| **Economy** | `POST /api/v1/enterprise/hub/labor/vacancies`, `POST .../marketplace/projects` | Hiring, quadratic voting, and adjudication |
| **Jira & Chat** | `POST /api/v1/enterprise/hub/jira/issues`, `POST .../channels/{id}/messages` | Epic/wave tracking and `#corp` updates |
| **Forge** | `POST /api/v1/forge/repos/refresh`, `POST /api/v1/forge/issues`, `POST .../pulls` | Repo index, issues, staging, PR council |
| **Sync** | `POST /api/v1/forge/reconcile`, `GET /api/v1/forge/kanban` | Git state reconciliation and Kanban sync |

## 3. References & Guardrails

- **Prompt Templates & Slash Variants:** See [references/prompt_templates.md](references/prompt_templates.md).
- **Privacy Firewall & Release Gates:** See [references/privacy_and_release_gates.md](references/privacy_and_release_gates.md).
- **Full Release Conveyor Runbooks:** See `forge-portfolio-maintenance-prompt.md` and `staging-to-forge-to-github-release-conveyor.md`.

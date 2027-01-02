---
type: Skill
name: oss-portfolio-upgrader
title: "Oss Portfolio Upgrader"
description: "Audit, plan LOC-weighted waves, batch-upgrade, verify (with DORA CFR/DRR/DFR and git diff worker honesty), publish to GitHub with CISO private-repo quarantine, and verify 4-surface parity across OSS, experimental prototypes, and pack portfolios."
status: draft
tags: [tqr, skill, battery-factory-flows]
generated: { by: "agent:tqr-pack-curator", at: "2026-12-25T22:30:00Z" }
verified: []
stale_after: "2027-06-25"
---

## 📐 TQR Concept Contract

```yaml
routing:
  when:
    - oss-batch-upgrade
    - portfolio-upgrade
    - batch-repo-update
    - publish-github-profile
    - sync-github-about
    - multi-repo-upgrade
    - 5-tier-tests
    - rust-core-migration
  reads:
    - domains/coding/runbooks/engineering/oss-portfolio-batch-upgrade-playbook.md
    - okf/standards/classic-tdd.md
    - domains/software_factory/standards/triage_l1_l9.md
  never_load:
    - okf/ccm-playbook.md
  tools: [call_mcp_tool, run_command, read_file, write_file, edit_file, invoke_subagent]
  computations:
    - skills/oss-portfolio-upgrader/scripts/portfolio_upgrader.py
  artifact: optional
```

# Skill: Portfolio Batch Upgrader v2.1 (`oss-portfolio-upgrader`)

Standardize, verify, and publish multi-repository Python and Pure Safe Rust portfolios across `oss`, `prototypes`, `packs`, and `all` tracks. Enforce CISO private-repo quarantine (`tqr-packs/private/*`, `private-*`, and `REGISTRY.json` `"visibility": "private"`) before any GitHub operation.

## ⚡ Seven Deterministic Actions

1. **`audit`**: Run track-aware static and git hygiene checks. Verify PEP 639, `[project.urls]`, `LICENSE`, `#![forbid(unsafe_code)]`, `.gitignore`, cache leaks, tags, visibility, and DORA `CFR` / `DRR` / `DFR` baselines.
2. **`plan-waves`**: Pack repositories into LOC-weighted Bernstein-disjoint worker waves (`W_i ∩ W_j = ∅`). Isolate `>= 2,000` LOC codecs and cap waves at 4 workers.
3. **`upgrade`**: Update `.gitignore`, untrack cached artifacts, and fix PEP 639 classifiers. Inject `[project.urls]` and scaffold `ci.yml` and `SECURITY.md` (`dry_run=True` default). Require OpenSpec brownfield delta (`>= 3` files).
4. **`verify-repo`**: Run `cargo test`, `cargo build --release`, `pytest -q -W error`, `examples/*.py`, `ruff`, `mypy --strict`, `bandit`, `DefenseInDepthScanner`, `audit_worker_diff_honesty` (`git diff` vs. worker-reported changed files), and optional `mutmut`.
5. **`publish-github`**: Publish sequentially with `pacing_seconds=3.5` and `15s -> 30s -> 60s` exponential backoff on HTTP 403/429. Block `--public` on any quarantined private repository.
6. **`sync-about`**: Update GitHub description, `--homepage` (public repositories only), and lowercase topics via `gh repo edit`.
7. **`sync-profile`**: Audit 4-surface parity across local repositories, `gh repo list`, `maintainer.github.io/assets/js/catalog.js`, `maintainer/README.md`, and `public_repos_registry.json` alongside `tqr orbit status` (`1σ/2σ/3σ` drift).

## 📊 DORA Quality & Worker Honesty Gates

- **CFR (Change Failure Rate):** Percentage of releases causing production incidents or immediate rollbacks.
- **DRR (Deployment Rework Rate):** `(Unplanned bug-fix deployments / Total deployments) * 100`.
- **DFR (Defect Fix Ratio):** Rolling ratio of `fixes / total released items` paired with open issue backlog trend.
- **Worker Diff Honesty (`git diff`):** Compare worker-reported modified files against `git status --porcelain` / `git diff --name-only`; reject and retry on omissions or phantom claims.

## 🦀 Hybrid Python + Safe Rust Acceleration, Benchmarks & Hardening

- **Rust Bottleneck & IPC Pattern:** Compile release binaries with `[profile.release]` (`opt-level = 3`, `lto = "thin"`, `codegen-units = 1`). Add a `--worker-loop` persistent JSON-line daemon (`scrubbed env`, `close_fds=True`, bounded stdout cap, mtime/size auto-restart) and stream large files directly in Rust via `archive_path` / `log_path` rather than hex-encoding payloads over stdio.
- **Quantitative Benchmark Gate:** Maintain `benchmarks/bench_rust_vs_python.py` (`--quick` in CI, `--json` for `docs/BENCHMARKS.md`) using deterministic `hashlib.shake_128` payloads (Ruff `S311`-clean) and asserting 100% Rust == `--no-rust` output/receipt parity on every workload.
- **Defense-in-Depth Hardening:** Enforce pre/post-open `S_ISREG` / `is_file()` checks against POSIX FIFO/device hangs, reject caller-supplied internal arena paths, cap archive member counts and Zstd/DEFLATE frame windows before allocation, keep hard security gates dominant over user allowlists, support optional root-directory confinement on MCP path arguments, enable Ruff `"S"` rules in `pyproject.toml`, and enforce `-D clippy::unwrap_used -D clippy::expect_used` on production Rust binaries.

## 🛠️ CLI, SDK & MCP Interfaces

```bash
# Audit, orbit drift, and plan waves across tracks
tqr portfolio audit --track all --json
tqr orbit status --json
tqr portfolio plan-waves --track oss --json

# Dry-run batch upgrade and 4-surface parity check
tqr portfolio upgrade --track prototypes --json
tqr portfolio sync-profile --track all --offline --json

# Execute publish with rate pacing (requires --execute)
tqr portfolio publish-github --track prototypes --tag v1.0.0 --execute --json
```

```python
from tqr import TQRClient

client = TQRClient()
audit = client.portfolio.audit(track="oss")
waves = client.portfolio.plan_waves(track="oss")
parity = client.portfolio.sync_profile(track="all", offline=True)
```

Expose `oss-portfolio-upgrader` to MCP via `tqr_battery_invoke(battery_id="oss-portfolio-upgrader", params={"action": "audit", "track": "all"})`.

## 🛡️ CISO Quarantine & Invariants

- Never pass `--public` for quarantined private packs (`tqr-packs/private/*`), `private-citation-verifier`, any `^private(-|_|$)` slug, or any `REGISTRY.json` entry with `"visibility": "private"`.
- Never attach a public `Interactive_Lab` or `--homepage` URL to a private repository.
- Always run `tqr portfolio audit` and `sync-profile` before `publish-github --execute`.

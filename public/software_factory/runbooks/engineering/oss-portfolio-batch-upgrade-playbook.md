---
type: Reference
title: "RB-ENG-11: OSS Portfolio Batch Upgrade & 7-Gate Verification Playbook"
description: "Repeatable TQR playbook for upgrading multi-repo Python + Pure Safe Rust OSS portfolios with 5-tier testing, #![forbid(unsafe_code)] subpackages, Tiered Apache-2.0/MIT licensing, Eloquence docs, and GitHub About sync."
tags: [coding, engineering, oss, rust, testing, mutmut, hypothesis, atheris, tqr]
status: stable
generated: { by: "agent:antigravity", at: "2026-12-02T00:30:00Z" }
verified:
  - { by: "human:maintainer", at: "2026-12-02T00:30:00Z" }
stale_after: "2027-06-02"
ccm_layer: runbooks
domain: coding
tqr_version: "2026.12.02"
---

# RB-ENG-11: OSS Portfolio Batch Upgrade & 7-Gate Verification Playbook

**Canonical Skill:** [`oss-portfolio-upgrader`](../../../../skills/oss-portfolio-upgrader/SKILL.md) · **Automation:** [`portfolio_upgrader.py`](../../../../skills/oss-portfolio-upgrader/scripts/portfolio_upgrader.py)

---

## 1. Seven Portfolio Gates (Per Repository)

| # | Gate | Requirement | Verification Sensor |
| :-: | :--- | :--- | :--- |
| **1** | **PEP 639 Licensing & OPSEC** | `Apache-2.0` + `NOTICE` (flagships) or `MIT` (utilities); no legacy license classifiers; author email `61395455+contributor@users.noreply.github.com` | `tomllib` + verbatim `LICENSE` check |
| **2** | **Pure Safe Rust Core** | `#![forbid(unsafe_code)]` in `rust/src/*.rs`; zero `cdylib`/`ctypes`/`extern "C"`/`pyo3`/`unsafe`; persistent `--worker` pipe + `src/<pkg>/rust_core/` (`parents[3]`) | `cargo test` + `cargo build --release` + token scan |
| **3** | **5-Tier Test Pyramid** | `tests/{unit,integration,property,fuzz,mutation}/` (`hypothesis` `@given` + `RuleBasedStateMachine`, `atheris.FuzzedDataProvider`, `[tool.mutmut]`) | `pytest -q -W error --cov-branch` + `mutmut run` |
| **4** | **Runnable Examples** | `examples/01_quickstart.py`, `02_real_world_pipeline.py`, `03_edge_cases_and_benchmark.py`, `examples/README.md` | Subprocess execution (`rc == 0`) |
| **5** | **Static & Security Gates** | Zero lint, strict type, or security findings | `ruff check`, `mypy --strict`, `bandit -q -r src/` |
| **6** | **Eloquence Docs** | `<= 55`-word problem-selling `README.md` lead, `When NOT to Use`, 5-layer `docs/ARCHITECTURE_AND_RATIONALE.md` + `docs/USAGE_AND_EXAMPLES.md` | `tqr eloquence audit` (`github_readme`) |
| **7** | **GitHub About & Git Hygiene** | `12–20` curated lowercase topics + accurate description via `gh api`; zero untracked `mutants/`/`.mutmut-cache`/`rust/target/` | `git status --porcelain` + `gh repo list` |

---

## 2. LOC-Weighted Bernstein Parallel Wave Partitioning

To prevent stragglers and `rustc -C lto` memory contention in WSL:
1. **Large Codecs (`>= 2,000` LOC):** Assign **1 repo per subagent** (`quipu`, `qloom`, `orthography`, `rationale-engine`, `eloquence-engine`).
2. **Medium Packages (`600–1,999` LOC):** Assign **2–3 repos per subagent**.
3. **Micro-Utilities (`< 600` LOC):** Pack up to **4 repos per subagent**.
4. **Concurrency Cap:** Run at most **4 parallel `self` subagents** per wave, always verified via `tqr_concurrency_gate` (`conflicts_count == 0`).

---

## 3. Mutmut 3.9 & Binary Worker Invariants (`EXP-059`)

- Never include `rust_core/worker.py` (blocking `subprocess.Popen` IPC) or multi-thousand-entry static lexicons in `[tool.mutmut] paths_to_mutate`.
- Always include `"src/<pkg>/"` (plus `"docs/"`, `"SKILL.md"`, `"rust/"`, `"examples/"`) in `also_copy` when mutating specific files, and set `pytest_add_cli_args = ["-p", "no:randomly", "-p", "no:cacheprovider"]`.
- For tight `< 200 µs` kernels (`tqr-core`), use compact 5-byte binary framing (`[op: u8][len: u32 LE]` + raw `f64` LE bytes) over `--worker` rather than JSON.

---

## 4. v2.0 Multi-Track CLI, CISO Quarantine & 4-Surface Parity

Use `tqr portfolio` (`src/tqr/portfolio/manager.py`) across `oss`, `prototypes`, `enterprise`, and `all` tracks:

1. **Audit & Plan:** `tqr portfolio audit --track all --json` and `tqr portfolio plan-waves --track oss --json`.
2. **Batch Hygiene Upgrade:** `tqr portfolio upgrade --track prototypes --execute --commit --tag v1.0.0 --json`.
3. **CISO Private-Repo Quarantine:** `is_private_repo()` blocks `--public` publishing, public `--homepage` URLs, and public showcase leaks for `editorial_corpus`, `editorial_corpus-zeigarnik-citation-verifier`, `^editorial_corpus(-|_|$)`, and `REGISTRY.json` `"visibility": "private"`.
4. **Rate-Paced Publishing:** `tqr portfolio publish-github --track prototypes --tag v1.0.0 --execute` paces sequential `gh` calls (`3.5s`) with `15s -> 30s -> 60s` exponential backoff on HTTP 403/429.
5. **4-Surface Parity:** `tqr portfolio sync-profile --track all --offline --json` (or live `gh repo list`) checks local repos, GitHub, `contributor.github.io/assets/js/catalog.js`, `contributor/README.md`, and `public_repos_registry.json`.

---
type: Reference
title: Empirical Command Co-occurrence Matrix & Transition Graph
description: Forward/backward sequential edges, sideways Friends (PMI > 1.2, co-success >= 0.85), Opponent failure-to-recovery pairs, and Neutrals from 89,076 empirical window pairs across 602 sessions.
tags: [commands, cooccurrence, pmi, recovery, graph, tqr]
status: stable
generated: { by: "agent:antigravity", at: "2026-12-02" }
verified:
  - { by: "agent:antigravity", at: "2026-12-02" }
stale_after: "2027-06-02"
ccm_layer: relations
---

# Empirical Command Co-occurrence Matrix

> **Baseline Corpus:** `602` sessions, `43,461` atomic command events, `3,123` unique canonical commands (`1,597` recurring), and `89,076` sliding-window pairs (`session_mining_stats.json`).  
> **Classification:** **Friends** = `993` pairs (`PMI > 1.2`, `co_success_rate >= 0.85`); **Neutrals** = `180` pairs (`|PMI| <= 0.5`); **Opponents** = empirical `failed_cmd -> recovery_cmd` transitions.

---

## 1. Forward & Backward Sequential Transitions (Top Empirical Edges)

| From (Backward Prereq) | To (Forward Next) | Transitions | Empirical Pattern |
| :--- | :--- | :---: | :--- |
| `gemini-env-python -c <INLINE_PY>` | `gemini-env-python <SCRATCH_SCRIPT>` | **184** | Inline probe escalated to persistent scratch script (reverse: `173`) |
| `gemini-env-ruff <TARGET>` | `gemini-env-mypy <TARGET>` | **103** | Lint pass immediately followed by static type check |
| `ls -la <TARGET>` | `gemini-env-python <SCRATCH_SCRIPT>` | **93** | Stage-0 path verification before executing scratch automation (reverse: `89`) |
| `ls -la <TARGET>` | `grep <TARGET>` | **84** | Directory layout recon before content search (reverse: `79`) |
| `ls -la <TARGET>` | `cat <TARGET>` | **78** | File discovery followed by file read (reverse: `59`) |
| `grep <TARGET>` | `grep -n <TARGET>` | **72** | Broad match narrowed to line-numbered match (reverse: `56`) |
| `ls -la <TARGET>` | `ls <TARGET>` | **64** | Detailed listing paired with compact directory listing (reverse: `50`) |
| `docker exec editorial_corpus_mw_web <TARGET>` | `gemini-env-python -c <INLINE_PY>` | **61** | MediaWiki container check followed by quick verification (reverse: `47`) |
| `mkdir -p <TARGET>` | `mv <TARGET>` | **59** | Target directory creation before file relocation |
| `cd <TARGET>` | `./manage.sh` | **54** | Workspace entry followed by TQR/repo manager (reverse: `31`) |
| `mypy` | `pyright` | **53** | Dual static type-checker gate |
| `gemini-env-ruff <TARGET>` | `gemini-env-ruff --fix <TARGET>` | **51** | Lint failure auto-remediated with `--fix` |
| `cd <TARGET>` | `git status` | **50** | Repository root entry followed by VCS state check (reverse: `39`) |
| `ruff check .` | `ruff format .` | **45** | Repo-wide lint paired with deterministic formatting |
| `mcp:tqr:tqr_gate0_inspect` | `gemini-env-python <SCRATCH_SCRIPT>` | **43** | Gate-0 inspection preceding scratch execution |

---

## 2. Sideways Friends (`PMI > 1.2`, `co_success_rate >= 0.85`, `N = 993`)

| Command A | Command B | Co-occ. | PMI | Co-Success | Workflow Bond |
| :--- | :--- | :---: | :---: | :---: | :--- |
| `conda list -n gemini-env` | `conda uninstall -y -n` | 5 | **13.524** | 1.000 | Package inspection & clean removal |
| `cp <TARGET> scripts/filament.py` | `cp <TARGET> scripts/runner.py` | 6 | **13.372** | 1.000 | Paired harness module staging |
| `gemini-env-python -m pytest ... -q` | `gemini-env-python -m tqr.cli triad registry --json` | 5 | **13.109** | 1.000 | Test pass + Triad registry attestation |
| `gemini-env-python .ai/harness/code_graph.py` | `gemini-env-ruff .ai/harness/code_graph.py` | 5 | **13.109** | 1.000 | Harness execution + lint parity |
| `gemini-env-npx --yes <TARGET>` | `gemini-env-npx --yes <TARGET> -y` | 20 | **12.939** | 0.900 | Non-interactive JS/CLI tool runs |
| `mcp:eloquence-engine:eloquence_chain` | `mcp:eloquence-engine:eloquence_fsm` | 6 | **12.787** | 1.000 | Rhetoric chain + FSM state audit |
| `chmod scripts/check_secret_rotation.py` | `gemini-env-python scripts/check_secret_rotation.py` | 7 | **12.720** | 1.000 | Executable permission + secret audit |
| `ln -s` | `mv` | 18 | **12.202** | 1.000 | Symlink staging & atomic path move |
| `python3 blast_gate.py` | `python3 critic_gate.py` | 7 | **12.179** | 1.000 | Blast-radius + critic harness gates |
| `convert <TARGET>` | `tesseract <TARGET> -l` | 5 | **12.109** | 1.000 | Image preprocessing + OCR pipeline |
| `python3 .ai/harness/tiered_memory.py` | `python3 curriculum_gate.py` | 5 | **12.050** | 1.000 | Memory tiering + curriculum gate |
| `git <TARGET> branch -m main` | `git <TARGET> init` | 7 | **12.010** | 0.857 | Repo initialization on `main` |
| `python3 .ai/harness/searchkit.py` | `python3 commit_msg.py` | 6 | **11.828** | 1.000 | Bounded search + commit message validation |
| `gh api DELETE <TARGET>` | `gh api PATCH <TARGET>` | 6 | **11.787** | 1.000 | GitHub API resource cleanup & update |
| `mcp:tqr_tqr:tqr_pdd_speckit_verify` | `mcp:tqr_tqr:tqr_proposal_rationale` | 6 | **11.635** | 1.000 | SpecKit verification + 5-layer rationale |
| `python3 .ai/harness/okf_graph.py` | `python3 anti_pattern_gate.py` | 5 | **11.524** | 1.000 | OKF graph check + anti-pattern gate |
| `mcp:eloquence-engine:eloquence_audit` | `mcp:orthography:orthography_chain` | 8 | **11.143** | 1.000 | Eloquence polish + Ukrainian Orthography 2026 |
| `git rev-parse HEAD` | `git rev-parse HEAD~1` | 12 | **11.050** | 1.000 | Commit range diff anchor |

---

## 3. Opponents / Enemies (Failure → Recovery Pairs)

| Failed Command | Failure Tag | Recovery Command | Count | Root Lesson |
| :--- | :--- | :--- | :---: | :--- |
| `gemini-env-npm <TARGET>` | `http_404` | `gemini-env-npm` | 40 | Verify package/registry flag before scoped npm call |
| `gemini-env-python <SCRATCH_SCRIPT>` | `exit_code_1` | `gemini-env-python -c <INLINE_PY>` / `ls -la <TARGET>` / `grep -n <SCRATCH_SCRIPT>` | 28 / 15 / 12 | Inspect missing path or failing line before re-running |
| `gemini-env-python -c <INLINE_PY>` | `exit_code_1 / http_403 / enoent` | `gemini-env-python <SCRATCH_SCRIPT>` | 23 / 14 / 11 | Migrate inline `-c` to `scratch/&lt;script>.py` + Rule 11 headers |
| `mempalace search GPU support` | `traceback` | `pip` | 22 | Verify local CUDA/ONNX runtime before GPU queries |
| `rm <TARGET>` | `status_error` | `mv <TARGET>` | 22 | Prefer reversible move/quarantine over `rm` |
| `mcp:filesystem:write_file` | `status_error` | `gemini` | 20 | Respect workspace boundaries on MCP filesystem calls |
| `ls -la <TARGET>` | `exit_code_2 / enoent` | `gemini-env-python <SCRATCH_SCRIPT>` / `grep <TARGET>` / `gemini` | 19 / 12 / 12 | Check parent path existence first (Stage 0) |
| `rg -n <TARGET>` | `exit_code_127` | `grep <TARGET>` | 15 | Fallback to `grep -n` when `rg` is absent in container/PATH |
| `python -c <INLINE_PY>` | `traceback` | `pip` / `ls <TARGET>` | 15 / 13 | Use `gemini-env-python` and `scratch/` scripts |
| `docker exec editorial_corpus_mw_web <TARGET>` | `exit_code_1` | `gemini-env-python <SCRATCH_SCRIPT>` | 14 | Move complex MediaWiki operations to `WikiService` API scripts |
| `.ai/bin/tqr <TARGET>` | `exit_code_2` | `.ai/bin/tqr` | 13 | Check CLI `--help` / subcommand signature first |
| `ls <TARGET>` | `enoent` | `echo` | 12 | Verify target directory existence before listing |
| `gemini-env-ruff <TARGET>` | `exit_code_1` | `gemini-env-ruff --fix <TARGET>` | 11 | Auto-fix safe lint formatting rules before re-testing |
| `gemini-env-python <SCRATCH_SCRIPT>` | `exit_code_127` | `python3 <SCRATCH_SCRIPT>` | 11 | Verify `gemini-env` path & `BypassSandbox=true` |

---

## 4. Neutrals (`|PMI| <= 0.5`, `N = 180`)

High-frequency commands that co-occur incidentally across general sessions without strong statistical coupling:

| Command A | Command B | Co-occ. | PMI | Co-Success | Interpretation |
| :--- | :--- | :---: | :---: | :---: | :--- |
| `gemini-env-python -c <INLINE_PY>` | `gemini-env-python <SCRATCH_SCRIPT>` | 1,091 | +0.157 | 0.533 | Ubiquitous general-purpose Python execution |
| `gemini-env-python -c <INLINE_PY>` | `ls -la <TARGET>` | 407 | -0.104 | 0.641 | Background inspection vs. ad-hoc Python |
| `gemini-env-python -c <INLINE_PY>` | `grep <TARGET>` | 272 | -0.048 | 0.456 | Independent search & scripting steps |
| `docker exec editorial_corpus_mw_web <TARGET>` | `gemini-env-python <SCRATCH_SCRIPT>` | 152 | +0.439 | 0.539 | Mixed editorial_corpus container & local script tasks |
| `gemini-env-python <SCRATCH_SCRIPT>` | `ls <TARGET>` | 138 | -0.041 | 0.609 | Standard file check around script runs |
| `gemini-env-python -c <INLINE_PY>` | `git status` | 91 | -0.162 | 0.703 | Orthogonal VCS check |
| `gemini-env-python <SCRATCH_SCRIPT>` | `which` | 74 | +0.186 | 0.216 | Environment binary discovery vs. script runs |
| `gemini-env-python <SCRATCH_SCRIPT>` | `gemini-env-ruff <TARGET>` | 67 | -0.338 | 0.224 | Orthogonal execution and linting passes |

---

## 5. Workflow Transition Graph

```mermaid
flowchart LR
  S0["Stage-0 Check (ls -la / grep / tqr_gate0_inspect)"] --> SCR["gemini-env-python scratch.py"]
  SCR -->|"lint + type gate"| RUF["gemini-env-ruff --fix"]
  RUF --> MYP["gemini-env-mypy"]
  MYP --> PYR["pyright"]
  PYR --> TST["pytest -q"]
  TST --> OKF["okf_ccm_lint.py + l0_budget.py"]
  SCR -->|"editorial_corpus editorial"| ELO["eloquence_audit + orthography_chain"]
  SCR -.->|"failure: exit_code_1 / http_403"| REC["Quarantine Check -> Rule 11/16 + Path Verify"]
  REC --> SCR
```

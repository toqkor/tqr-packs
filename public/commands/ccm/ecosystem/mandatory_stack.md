---
type: Reference
title: Mandatory Ecosystem Stack (Plugins, Skills, Hooks, OSS & MCP)
description: Complete governance matrix of 6 mandatory plugins, 195 skills, 6 8k-guarded hooks, 23 OSS packages, and MCP servers across the TQR workspace.
tags: [ecosystem, plugins, skills, hooks, oss, mcp, tqr]
status: stable
generated: { by: "agent:antigravity", at: "2026-12-02" }
verified:
  - { by: "agent:antigravity", at: "2026-12-02" }
stale_after: "2027-06-02"
ccm_layer: ecosystem
---

# Mandatory Ecosystem Stack

All CLI workflows and subagent waves operate within this attested ecosystem across `~/.gemini/config/plugins`, `~/.config/tqr`, `${HOME}/src/projects/oss`, and registered MCP servers.

---

## 1. Mandatory Plugins (`${HOME}/.gemini/config/plugins/`, 7 Plugins)

| Plugin | Source / Type | Role & Mandatory Gate |
| :--- | :--- | :--- |
| `tqr` | Local plugin | Core Gate-0 rules (`tqr_mandatory.md`), 60 TQR MCP tools, Pre/PostInvocation & Stop hooks. |
| `tqr-roster` | Symlink → `.ai/plugins/tqr-roster` | Multi-domain subagent roster (`AGENTS.md`, `roster-engine` MCP, `Depth<=2`, `Scout<=2000B`). |
| `context-mode` | Local plugin | Context-budget firewall (`ctx_execute`, `ctx_search`, `ctx_index`) preventing raw log/HTML dumps (Gate 0 Rule 20). |
| `gemini-cli-security` | Local plugin | `osvScanner` dependency vulnerability audit + `securityServer` static analysis & PoC context. |
| `ponytail` | Local plugin | Technical debt, code review, and structural audit helpers. |
| `google-workspace-cli` | Local plugin (`0.22.5`) + `${HOME}/.local/bin/gws` | 95+ `gws` skills + `tqr drive` `DriveDowngradeGuard` (Dual-Cap `<=5 GiB` bus, `<=75%` live quota, `>=5 GiB` Gmail headroom). |
| `google-colab` | Installed plugin (`1.0`) + Auth-Only `gcloud 596.0.1` | `colab-operator` (`google-colab-cli 0.8.1`), `colab-mcp`, `tqr colab`, and `tqr quota` Zero-Overage Guard (`colab pay` / `gcloud billing` blocked). |

---

## 2. Core Governance & Domain Skills (`~/.local/share/tqr/skills/`, 195 Skills)

| Skill | Domain | Mandatory Trigger / Usage |
| :--- | :--- | :--- |
| `commands-curator` | `commands` | JIT command lookup, 17-pattern quarantine pre-flight, and `mine_sessions.py` refresh. |
| `classic-tdd` | `coding` | Default Red → Minimal Green → AST/Benchmark Refactor cycle (`tqr pdd tdd`). |
| `ukrainian-orthography` / `editorial_corpus-orthography` | `editorial_corpus` / `eloquence` | Ukrainian Orthography 2026 (§§ 1–168) linting and formatting (`orthography_chain`). |
| `eloquence-architect` | `eloquence` | Mandatory final human-presentation polish (`eloquence_audit`, `eloquence_ste100`). |
| `roster-orchestrator` / `visual-ui-review` | `coding` / UI | Bernstein wave orchestration, dialectical arbitration & desktop+mobile UI diff verification. |
| `code-security` / `llm-security` / `security-gate` | `coding` / `editorial_corpus` | Agents Rule of Two, OWASP Agentic 2026, CWE-78/79/400/552 prevention. |
| `bounded-search` / `hazy-rtk-context-engine` | `coding` | 4-step bounded codebase search, STAIR/BASED recall, and RTK proxy compression. |
| `context-cascade-architect` / `open-knowledge-format` | `okf` | Progressive disclosure (L0–L4), OKF v0.2 frontmatter, and `<2k` token L0 budgets. |
| `proposal-rationale` | `coding` / PDD | 5-layer first-principles rationale (`tqr_proposal_rationale`). |
| `quipu` / `qloom` / `convergence_engine` / `pause-effect` | `coding` / `okf` | Structured provenance, algebraic handoffs, semantic transduction, and 8k skeletonization. |
| `semver-gate` / `oss-portfolio-upgrader` | `coding` / `oss` | AST API contract, PEP 561/740 wheel security, and 5-tier OSS upgrade waves. |

---

## 3. Mandatory Hooks (`~/.config/tqr/hooks.json`, 6 Hooks, Ceiling <= 8,000 Chars)

Every hook MUST stay `<= 8,000` characters per Gate 0 Rule 21 (DOU-62577), verified by `hook_guard.py` / `tqr-hook`:

| Hook Name | Lifecycle Event | Command / Binary | Guard / Purpose |
| :--- | :--- | :--- | :--- |
| `prompt-logger` | `PreInvocation` | `gemini-env-python ~/src/tqr/scripts/log_prompt_hook.py` | Audit log of incoming user prompts. |
| `gate0-sentinel` | `PreInvocation` | `tqr hook preinvocation` | Enforces Gate-0 readiness and environment invariants. |
| `awesome-guards` | `PreInvocation` / `Stop` | `gemini-env-python ~/src/tqr/scripts/awesome_guards_hook.py` | Pre-flight and stop-time safety/leak checks. |
| `security-guidance` | `PreToolUse` (`write_file\|edit_file\|run_command`) | `tqr hook pretooluse` (`timeout: 10`) | Blocks CWE-78/79/secrets & unsafe commands before execution. |
| `tqr-linter` | `PostInvocation` | `gemini-env-python ~/src/tqr/scripts/tqr_hook.py` | Post-turn OKF/CCM and output integrity check. |
| `stop-sentinel` | `Stop` | `tqr hook stop` | Final completion gate and receipt verification. |

---

## 4. `oss/` Packages (`${HOME}/src/projects/oss/`, 23 Packages)

Zero-dependency Python 3.10+ (`dependencies = []`) paired with `#![forbid(unsafe_code)]` Pure Safe Rust (`rlib` + `--worker` CLI) across 20 accelerated production packages, 2 pure-Python packages, plus `oss-template`:

| Package | Ver. | License | CLI Entrypoint | Core Role |
| :--- | :---: | :---: | :--- | :--- |
| `quipu` | `2.0.0` | `Apache-2.0` | `quipu` | `QUIPU/2.0` columnar data & provenance codec (`quipu-rs`) |
| `qloom` | `2.0.0` | `Apache-2.0` | `qloom` | `QLOOM/2.0` algebraic agent state & Bernstein handoff (`qloom-rs`) |
| `eloquence-engine` | `2.3.0` | `Apache-2.0` | `eloquence-engine` | Multilingual rhetoric, cadence, euphony & STE100 (`eloquence-rs`) |
| `rationale-engine` | `2.0.0` | `Apache-2.0` | `rationale-engine` | 5-layer proposal rationale & MCDA sensitivity (`rationale-rs`) |
| `orthography` | `1.0.0` | `Apache-2.0` | `orthography` | Ukrainian Orthography 2026 (§§ 1–168) linter/LSP (`orthography-rs`) |
| `pause-effect` | `2.0.0` | `Apache-2.0` | `pause-effect` | Prosodic sparse topic extractor & 8k skeletonizer (`pause-effect-rs`) |
| `semver-gate` | `1.0.0` | `Apache-2.0` | `semver-gate` | AST API contract, wheel security & TDD witness gate (`semver-gate-rs`) |
| `tqr-core` | `0.2.0` | `Apache-2.0` | `tqr-core` | Binary-framed Rust kernels: STAIR RRF, BASED, audit (`tqr-core-rs`) |
| `mcp-chaining` | `1.2.0` | `Apache-2.0` | `mcp-chain` | Topological tool mesh & BM25+trigram discovery (`mcp-chaining-rs`) |
| `tool-chaining` | `1.0.0` | `Apache-2.0` | `tool-chain` | Multi-class tool chaining & 3-color DFS engine (`tool-chaining-rs`) |
| `skill-breed` | `1.0.0` | `Apache-2.0` | `skill-breed` | Evolutionary skill recombination with heterosis gate (`skill-breed-rs`) |
| `roster-engine` | `1.0.0` | `Apache-2.0` | `roster-engine` | Composable multi-agent roster, bloat guards & arbitration (`roster-rs`) |
| `bounded-search` | `1.1.0` | `MIT` | `searchkit` / `bounded-search` | Single-pass token-bounded 4-step search (`bounded-search-rs`) |
| `code-graph` | `1.1.0` | `MIT` | `code-graph` | Lexical AST call-graph & blast-radius analyzer (`code-graph-rs`) |
| `concurrency-gate` | `1.1.0` | `MIT` | `concurrency-gate` | Symmetric Bernstein (`RAW`/`WAR`/`WAW`) scheduler (`concurrency-gate-rs`) |
| `statefuzz` | `1.1.0` | `MIT` | `fsm-engine` | 7-invariant plan state-machine verifier & fuzzer (`fsm-engine-rs`) |
| `hook-guard` | `1.1.0` | `MIT` | `hook-guard` | 8,000-character hook ceiling guard + SHA-256 receipts (`hook-guard-rs`) |
| `metaharness` | `1.1.0` | `MIT` | `meta-harness` | Rules token-budget, skill-cap & 8k hook audit (`metaharness-rs`) |
| `skill-scanner` | `1.1.0` | `MIT` | `skill-scan` | Static security & policy scanner for agent skills (`skill-scanner-rs`) |
| `ste-writer` | `1.1.0` | `MIT` | `ste-writer` | ASD-STE100 Issue 9 & anti-AI fluff linter (`ste-writer-rs`) |
| `agent-sdlc` | `1.1.0` | `MIT` | `sdlc` | 6-phase spec-driven artifact workflow engine (Pure Python) |
| `expel` | `1.1.0` | `MIT` | `expel` | SQLite FTS5 failure-distillation memory across sessions (Pure Python) |
| `oss-template` | `0.1.0` | `MIT` | `oss-template` | Canonical zero-dep Python + Safe Rust OSS package scaffold |

---

## 4b. Track-3 `prototypes/` Arsenal (`${HOME}/src/projects/prototypes/`, 63 Products)

Unified routing via `tqr prototypes {list,inspect,advise,matrix,doctor,run}` and MCP `tqr_ideation_core_prototypes`:
Unified multi-track portfolio governance via `tqr portfolio {audit,plan-waves,upgrade,verify-repo,publish-github,sync-about,sync-profile}` (`oss-portfolio-upgrader` v2.0):
- **SDD, PR, Perf & Rust FFI:** `flowtoc`, `flakegate`, `shoshin-gate`, `rustport`, `cicerograph`
- **Release & Normative Citations:** `conda-polyglot-lock`, `lexblame`
- **Harness, Security & Swarms:** `stigmergy-guard`, `thymus-waf`, `stoic-gate`, `cogtop`, `habitops-diff`
- **ideation_core Strategy, Risk & Logic:** `decidestack`, `argborrow`, `oceanradar`, `meetpulse`, `fattail-sim`, `agudeza`, `tetralemma`
- **Eloquence, PKM & Corpus:** `negolint`, `myelingc`, `aporia`, `bm25-sieve`

---

## 4c. Commercial & Open-Core `enterprise/` Gateways (`${HOME}/src/projects/enterprise/`, Wave 8 Additions)

| Package | Ver. | License | CLI / MCP Entrypoint | Core Role |
| :--- | :---: | :---: | :--- | :--- |
| `openvex-gate` | `1.0.0` | `Apache-2.0 + Commercial` | `openvex-gate` / `-mcp` | EU CRA (`2024/2847`) CSAF 2.0, OpenVEX v0.2.0, SBOM, ENISA EUVD & 24h Art. 14 SRP linter |
| `pciscript-guard` | `1.0.0` | `Apache-2.0 + Commercial` | `pciscript-guard` / `-mcp` | PCI DSS 4.0.1 `6.4.3` & `11.6.1` payment-page script authorization, SRI/CSP & QSA ledger |
| `pact-pcf` | `1.0.0` | `Apache-2.0 + Commercial` | `pact-pcf` / `-mcp` | WBCSD PACT v3.0.0 `ProductFootprint` schema, `Decimal` mass-balance & OIDC/DataEvents gate |

---

## 5. Registered MCP Servers

| Server ID | Transport / Entry | Tool Scope | Primary Usage |
| :--- | :--- | :--- | :--- |
| `tqr` (`tqr-mcp`) | `python -m tqr mcp serve` | 60 tools | `tqr_gate0_inspect`, `tqr_commands_registry`, `tqr_security_gate`, `tqr_concurrency_gate`, `tqr_proposal_rationale`, `tqr_classic_tdd`, `tqr_battery_invoke` |
| `quipu` / `qloom` / `pause-effect` | `-m <pkg>.cli mcp` | 1 / 5 / 5 tools | `quipu_codec`, `qloom_verify`/`qloom_plan_waves`, `pause_effect_extract`/`compress` |
| `orthography` / `eloquence-engine` | `-m <pkg>.cli mcp` | 12 / 11 tools | `orthography_check`/`fix`/`chain`, `eloquence_audit`/`polish`/`ste100` |
| `rationale-engine` / `roster-engine` | `-m <pkg>.cli mcp` | 12 / 12 tools | `rationale_template`/`verify`/`mcda`, `roster_compose_squad`/`plan_waves`/`arbitrate` |
| `mempalace` | `mempalace-mcp` | 35+ tools | Spatial memory (`mempalace_search`, `mempalace_kg_query`, `mempalace_diary_write`) |
| `context-mode` | Plugin MCP | 10 tools | Sandboxed execution (`ctx_execute`, `ctx_batch`, `ctx_index`, `ctx_search`) |
| `context7` / `github` | Stdio / Remote MCP | Docs / GitHub | Version-pinned library docs (`resolve-library-id`, `query-docs`) & PR/issue ops |
| `gemini-cli-security` | Plugin MCP (`osvScanner`, `securityServer`) | 12 tools | Dependency CVE scanning & static security audit scope |
| `google-colab_colab-mcp` | `uvx git+https://github.com/googlecolab/colab-mcp` | 8 dynamic tools | Interactive browser Colab bridge (`open_colab_browser_connection`, `add_code_cell`, `run_code_cell`, `get_cells`) |
| `filesystem` / `sequential` / `ruff` / `memory` | `.gemini/settings.json` | Core IDE tools | Structured file ops, sequential thinking, Ruff checks & graph memory |

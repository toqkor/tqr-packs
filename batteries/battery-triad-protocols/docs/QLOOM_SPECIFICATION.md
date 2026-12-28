---
type: Reference
title: QLOOM/2.0 & QLOOM/1.0 — Quipu-Loom Algebraic State & Handoff Dialect Specification
description: Complete architectural specification, formal EBNF grammar, 10-law static verification proof model, progressive disclosure semantics, compatibility shims, and benchmarks for QLOOM/2.0 & QLOOM/1.0.
tags: [tqr, qloom, dialect, grammar, algebra, quipu, ccm, security, concurrency]
status: stable
generated: { by: "agent:antigravity", at: "2026-11-14T22:25:00Z" }
verified:
  - { by: "human:pack", at: "2026-11-25T13:00:00Z" }
stale_after: "2027-05-25"
tqr_version: "2026.11.25"
---

# QLOOM/2.0 — Quipu-Loom Algebraic State & Handoff Dialect

**`QLOOM/2.0`** (`.qloom`) is an open, standalone, dependency-free **typed algebraic state, execution-DAG, and handoff dialect** (also embedded natively in TQR via `tqr.qloom` and published standalone as the MIT `qloom` package). `QLOOM/2.0` maintains 100% lossless backward compatibility with persisted **`QLOOM/1.0`** packets (`upgrade_qloom_to_v2`, `downgrade_qloom_to_v1`) while adding research-backed ledger invariants, shadow/canary isolation (`face=R|V`), model-weight routing (`fine|medium|thick`), saga rollback witnesses, and visual CLI rendering (`qloom draw`).

> For the operator decision matrix (`QLOOM` vs `quipu` vs Markdown), 4-bridge `quipu` integration architecture, and end-to-end SDK/CLI/MCP/REST usage recipes, see `QLOOM_QUIPU_GUIDE.md`.

---

## 🗺️ Architectural Design (`tqr.qloom`)

```mermaid
flowchart TB
    HDR["~= QLOOM/1.0 Header (id · tier=L0..L4 · state=TaskState · parent=quipu-hex · epoch)"]

    subgraph PLANES["🧵 6 Orthogonal Algebraic Planes (QloomDocument AST)"]
        P1["@charter: goal · lock (forbid / budget<=8000) · mandate (ASD-STE100)"]
        P2["@lattice: Typed Columnar Relations · supersedes DAG · T0..T3 Trust"]
        P3["@weave: mode=inherit|share|branch · spin=Z|S · deps DAG · R={} & W={}"]
        P4["@contracts: Executable Clauses · requires · ensures · Safe witness_argv"]
        P5["@vault: Out-of-Band T2/T3 Content-Addressed Blob Quarantine"]
        P6["@pulse: focus Pointer · Filament Window · @pack · next & blockers"]
    end

    subgraph VERIFY["🛡️ 8-Law Static Verification Engine (tqr.qloom.verifier)"]
        V1["LAW_01 Knot Merkle Seal · LAW_02 Gate 0 Guard · LAW_03 Safe CWE-78 Argv"]
        V2["LAW_04 T0-T3 Non-Interference · LAW_05 Urton Spin & Bernstein Concurrency"]
        V3["LAW_06 Kahn DAG Acyclicity & Ref Closure · LAW_07 STE & 8k Ceiling · LAW_08 Progressology"]
    end

    SEAL["=~ Top-Cord Reconciliation Seal (knot=quipu-12hex · sha256=64hex · reconciled=true)"]

    subgraph PROJECT["🔭 Progressive CCM Disclosure Projector (project_qloom)"]
        T43["L4 Lossless Archive · L3 Full Active Verification"]
        T210["L2 Clean Swarm Worker (strips T2/T3 & @vault) · L1 Epistemic Brief · L0 Heartbeat"]
    end

    HDR --> PLANES
    P1 & P2 & P3 & P4 & P5 & P6 --> V1
    V1 --> V2 --> V3 --> SEAL
    SEAL --> T43 --> T210
```

---

## 1. Architectural Synthesis & Design Pillars

`QLOOM/1.0` unifies ten existing TQR subsystems inside a single pure-stdlib AST (`tqr.qloom`):

| Plane / Primitive | Synthesized TQR Foundations | Eliminated Failure Mode |
| :--- | :--- | :--- |
| **`@charter`** | Gate 0 (`gate0.py`), Hook Ceiling (`MAX_HOOK_OUTPUT_CHARS = 8000`), ASD-STE100 (`lint_ste`) | Prompt drift, unguarded secrets, vague goals, silent hook truncation (`DOU-62577`) |
| **`@lattice`** | Columnar schemas (`VALID_COLUMN_TYPES`), ExpeL `supersedes` DAG, Trust Tiers (`T0–T3`) | Repeated JSON keys, circular belief chains, unverified external claims leaking into specs |
| **`@weave`** | Urton `Z` (read-only) vs `S` (mutation) spin, FSM `TaskState`, `ConcurrencyGate` | Concurrent write-write / read-write data races in `share` workspaces |
| **`@contracts`** | PDD / SpecKit executable clauses, CWE-78 safe `list[str]` `witness_argv` | Shell-wrapper command injection, unverified completion claims |
| **`@vault`** | Content-addressed out-of-band `T2`/`T3` blob isolation | Prompt-injection smuggling from untrusted web/user artifacts into control flow |
| **`@pulse`** | public-pack / Syn-Code filament (`[-1] ==> @[0] ==> [+1]`), focus pointer | Loss of execution continuity across subagent handoffs |
| **`=~` Tail Seal** | Quipu Top-Cord (`quipu-<12hex>`) + full SHA-256 over canonical serialized body | Partial truncation, silent wire tampering, broken `L0..L4` parent provenance |

---

## 2. Formal EBNF Grammar

Comments begin with `#` outside double-quoted JSON strings. Bounded parser caps prevent adversarial inputs (`MAX_QLOOM_BYTES = 500_000`, `MAX_RELATIONS = 64`, `MAX_ROWS_PER_RELATION = 5_000`, `MAX_WEAVE_NODES = 512`).

```ebnf
qloom_doc     ::= header_line plane_block+ seal_line ;

header_line   ::= "~= QLOOM/1.0"
                  "id=" string_lit
                  ["tier=" ccm_tier]
                  ["state=" fsm_state]
                  ["parent=" string_lit]
                  ["epoch=" integer] ;

ccm_tier      ::= "L0" | "L1" | "L2" | "L3" | "L4" ;

plane_block   ::= charter_blk | lattice_blk | weave_blk | contracts_blk | vault_blk | pulse_blk ;

charter_blk   ::= "@charter {" ( goal_stmt | lock_stmt | mandate_stmt )* "}" ;
goal_stmt     ::= "goal:" string_lit ;
lock_stmt     ::= "lock" ident ":" ( "forbid" string_lit
                                   | "budget" ("tokens<=" integer | "chars<=" integer)+ ) ;
mandate_stmt  ::= "mandate" ident ":" "must" string_lit ;

lattice_blk   ::= "@lattice {" relation_blk* "}" ;
relation_blk  ::= "relation" ident "(" col_spec ("," col_spec)* ") {" row_line* "}" ;
col_spec      ::= ident ":" col_type ;
col_type      ::= "id" | "mod" | "tier" | "str" | "int" | "float" | "bool" | "ref" | "ref?" ;
row_line      ::= cell ( "|" cell )* ;
cell          ::= ident | string_lit | integer | float | "true" | "false" | "->" ident | "_" ;

weave_blk     ::= "@weave" ["mode=" ("inherit" | "share" | "branch")] "{" weave_node* "}" ;
weave_node    ::= "node" ident "spin=" ("Z" | "S") ["state=" fsm_state]
                  ["deps=[" ident_list "]"] ["R={" str_list "}"] ["W={" str_list "}"]
                  "->" ("pending" | "active" | "done" | "blocked" | "skipped") ;

contracts_blk ::= "@contracts {" clause_blk* "}" ;
clause_blk    ::= "clause" ident "{" ( "requires:" ref_list
                                     | "ensures:" string_lit
                                     | "witness_argv:" str_list )* "}" ;

vault_blk     ::= "@vault {" vault_blob* "}" ;
vault_blob    ::= "blob" ident "tier=" ("T2" | "T3")
                  "sha256=" string_lit "bytes=" integer
                  "origin=" string_lit "uri=" string_lit ;

pulse_blk     ::= "@pulse {" ( "focus:" ("_" | "->" ident)
                             | "filament:" string_lit
                             | "pack:" str_list
                             | "next:" str_list
                             | "blockers:" str_list )* "}" ;

seal_line     ::= "=~ knot=" string_lit "sha256=" string_lit ["reconciled=" ("true" | "false")] ;
```

Identifier lexical rule: `_IDENT_RE = ^[A-Za-z_][A-Za-z0-9_.\-:/]*$`. String literals use standard RFC 8259 double-quoted JSON encoding.

---

## 3. Eight Static Verification Laws (`tqr.qloom.verifier`)

`verify_qloom(doc_or_text, *, enforce_hook_ceiling=True)` evaluates all 8 laws and returns `{"valid": bool, "verdict": "VERIFIED" | "VIOLATION" | "SYNTAX_ERROR", "findings": [...], "metrics": ...}`:

1. **`LAW_01_KNOT_SEAL` (Merkle Integrity):** Computes `sha256(serialize_body(doc))`, derives `knot = f"quipu-{digest[:12]}"`, and rejects missing seals, digest mismatches, knot mismatches, or `reconciled=false`.
2. **`LAW_02_GATE0` (Security Invariant Guard):** Inspects the serialized wire through `check_gate_0_invariants()`.
3. **`LAW_03_SAFE_ARGV` (CWE-78 Non-Shell Witness):** Requires non-empty `witness_argv` on every `@contracts` clause; forbids whitespace or shell metacharacters `[;|&$`><\n\r]` in `argv[0]`; rejects shell command wrappers (`sh|bash|zsh|dash|ksh|cmd|powershell` with `-c`, `/c`, `-Command`).
4. **`LAW_04_TAINT_LATTICE` (`T0–T3` Non-Interference):** Builds the tainted ID set (`@vault` blobs + `@lattice` rows where `tier in {"T2", "T3"}`) and forbids any reference into that set from `@contracts.requires`, `@pulse.focus`, or `T0`/`T1` `@lattice` rows.
5. **`LAW_05_SPIN_AND_BERNSTEIN` (Spin Dualism & Concurrency Gate):**
   - Document `state` and every `node.state` must belong to `TaskState`.
   - `UrtonSpin.Z` (read-only) nodes must have empty write sets `W={}`.
   - `@weave mode=inherit` forbids any non-empty `W` set across all nodes.
   - Concurrent `pending`/`active` node pairs not ordered by `deps` ancestry are evaluated by `ConcurrencyGate.check_pair()`; `@weave mode=share` rejects any Bernstein conflict (`W∩W`, `W∩R`, or `R∩W`).
6. **`LAW_06_DAG_AND_REFS` (Acyclicity & Reference Closure):**
   - Runs Kahn's topological cycle detector on `@weave.deps` and `@lattice.supersedes`.
   - Verifies every `->id` reference resolves inside `doc.declared_ids()`, permitting deferred `@pulse.focus` only when `tier in {"L0", "L1"}` and `@weave.nodes` is empty.
7. **`LAW_07_STE_AND_CEILING` (Clarity & Wire Budgets):**
   - Joins Charter `goal`, Charter `mandates`, and `@pulse.next_actions` through `lint_ste()`.
   - Rejects wires exceeding `MAX_HOOK_OUTPUT_CHARS` (`8000`) when `enforce_hook_ceiling=True`, plus any Charter `budget` `tokens<=` or `chars<=` lock (`est_tokens = max(1, wire_chars // 4)`).
8. **`LAW_08_PROGRESSOLOGY` (Wire Efficiency & Progress):**
   - Computes `compression_saving_ratio = 1 - wire_chars / len(json.dumps(doc.to_dict(), indent=2))`.
   - Evaluates `evaluate_progress(capability_ld, consumption_lc)` from `pack`.

---

## 4. Progressive Disclosure Lattice (`project_qloom`)

| Target Tier | Included Planes | `@lattice` Row Pruning | Parent Knot Behavior |
| :--- | :--- | :--- | :--- |
| **`L0`** | `@charter`, `@pulse` | Omitted (`lattice` cleared) | Sets `parent` to source `knot`; recomputes seal |
| **`L1`** | `@charter`, `@lattice`, `@pulse` | Drops `superseded` and `T2`/`T3` rows; clears pruned `ref?` cells | Recomputes seal on projected body |
| **`L2`** | `@charter`, `@lattice`, `@weave`, `@contracts`, `@pulse` | Drops `superseded` and `T2`/`T3` rows | Ideal subagent dispatch envelope |
| **`L3`** | All 6 planes including `@vault` | Drops `superseded` rows; keeps `T2`/`T3` rows | Full verification envelope without stale claims |
| **`L4`** | All 6 planes verbatim | Lossless copy including `superseded` rows | Full archival checkpoint |

---

## 5. Measured Synthesis & Benchmark Telemetry

### `skill-breed` Heterosis Fusion (`scratch/breed_qloom.py`)

| Pair Bred | Heterosis Score | Gate Passed | Dominant Genes | DAG Edges |
| :--- | :---: | :---: | :---: | :---: |
| `quipu` × `tool-chaining` | `3.354x` | `True` | `3` | `12` |
| `quipu` × `llm-security` | `3.354x` | `True` | `3` | `12` |
| `open-knowledge-format` × `cognitive-agent-os` | `2.232x` | `True` | `2` | `8` |
| `asd-ste100` × `export-chat-zettel` | `3.354x` | `True` | `3` | `12` |
| `verification-before-completion` × `validating-json-data` | `2.232x` | `True` | `2` | `8` |
| `quipu` × `okf/standards/parallel_execution.md` | `3.042x` | `True` | `3` | `8` |

### `DecisionCrucible` & Runtime `sample_qloom()` Benchmark
- **`DecisionCrucible` Architecture Selection:** `L_d = 92.0`, `L_n = 75.0`, `L_c = 18.0`, `margin = 74.0`, `ideality_ratio = 5.111`, `verdict = GENUINE_PROGRESS` (`evaluate_progress(94.0, 17.0)` → `margin = 77.0`, `ideality_ratio = 5.529`).
- **Live Canonical `sample_qloom()` (`tqr qloom verify --json`):**
  - `doc_id = "epic.auth.v2"`, `tier = "L4"`, `knot = "quipu-43bf624bf0af"`, `findings_count = 0`, `ste_score = 100.0`.
  - `wire_chars = 1934`, `est_tokens = 483`, `json_equiv_chars = 4480`, `compression_saving_ratio = 0.5683` (`56.83%` smaller than formatted AST JSON).
  - `progressology`: `L_d = 96.0`, `L_n = 75.0`, `L_c = 12.09`, `margin = 83.91`, `ideality_ratio = 7.94`, `verdict = "GENUINE_PROGRESS"`.

---

## 6. Interfaces (CLI, Python SDK, MCP, REST, Battery)

| Surface | Entrypoint | Capabilities |
| :--- | :--- | :--- |
| **CLI** | `bin/tqr qloom {sample,verify,project,compile}` | Emit canonical sample, run 8-law gate, project `L0..L4`, round-trip `.qloom` <-> JSON |
| **Python SDK** | `TqrClient().qloom.{parse,dump,verify,project}` | Local in-process execution or HTTP remote delegation |
| **Python Stdlib API** | `from tqr import parse_qloom, dump_qloom, project_qloom, verify_qloom` | Zero-dependency AST, serializer, projector, and verifier |
| **MCP Tool** | `tqr_qloom_verify` | JSON verification verdict & optional `L0..L4` projected wire output |
| **REST Gateway** | `POST /api/v1/qloom/verify`, `POST /api/v1/qloom/project` | FastAPI endpoints on `tqr.server.app` |
| **Built-in Battery** | `qloom` (`evaluate_qloom_packet`) | Registered in `BatteryRegistry` under `Architecture` |

---

## 7. Visual Quipu-Loom Gallery (Real Ecosystem Specimens)

Every `QLOOM/1.0` envelope weaves **six orthogonal planes** (`@charter`, `@lattice`, `@weave`, `@contracts`, `@vault`, `@pulse`) across typed resource/claim warp threads, sealed by an Incan Quipu Merkle knot (`=~`):

---

### Specimen 1: `epic.auth.v2` — Complete Six-Plane State, Concurrency & Handoff Loom (`sample_qloom()`)

Illustrates `L4` archival state uniting Gate 0 locks (`@charter`), ExpeL belief supersession (`c2 supersedes ->c1` in `@lattice`), Bernstein-checked `mode=share` concurrency (`@weave`), CWE-78 non-shell `witness_argv` (`@contracts`), out-of-band `T2` quarantine (`@vault`), and active public-pack filament focus (`@pulse`):

`QLOOM Specimen 1 — epic.auth.v2 Six-Plane Algebraic Loom`

```mermaid
flowchart TB
    HDR["~= QLOOM/1.0 id='epic.auth.v2' tier=L4 state=MUTATION_PREPARE epoch=4"]
    CH["@charter: G0_NO_SHELL · G0_BUDGET (<=2000 tok / <=8000 chars) · STE_RULE"]
    LAT["@lattice: c2 (T0 verified) --supersedes--> c1 (T1 superseded) | c3 (T2 tentative) -> v_ext_rfc"]
    WV["@weave mode=share: t_audit (spin=Z, done) --> t_patch (spin=S, active) --> t_tests (spin=S, pending)"]
    CON["@contracts: clause C_UNIT · witness_argv=['pytest', 'tests/unit/test_auth.py', '-q']"]
    VLT["@vault: blob v_ext_rfc (tier=T2 · 4,096 B · LAW_04 isolated)"]
    PLS["@pulse: focus ->t_patch · [-1:t_audit] ==> @[0:t_patch] ==> [+1:t_tests]"]
    SL["=~ knot='quipu-43bf624bf0af' reconciled=true (56.83% smaller than JSON)"]

    HDR --> CH --> LAT --> WV --> CON --> PLS --> SL
    LAT -. "T2 quarantine" .-> VLT
```

---

### Specimen 2: Progressive CCM Disclosure Funnel (`L4 -> L2 -> L0`) & Live Staging Heartbeat

Demonstrates how `project_qloom(doc, tier)` strips `@vault`, `T2`/`T3` rows, and superseded claims before subagent dispatch (`L2`, `knot="quipu-05a678613cb8"`) or compresses a `238`-row staging loom into a `~150`-token `L0` startup pulse (`security_preventions_l0.qloom`, `knot="quipu-b3d75b2ccbcd"`):

`QLOOM Specimen 2 — Progressive CCM Disclosure Funnel`

```mermaid
flowchart LR
    L4["📦 Tier L4 Full Archive (6/6 Planes · knot='quipu-43bf624bf0af' · 1,934 B)"]
    L2["🛡️ Tier L2 Worker Dispatch (5/6 Planes · Strips @vault, T2 c3 & old c1 · knot='quipu-05a678613cb8')"]
    L0["⚡ Tier L0 Heartbeat Pulse (2/6 Planes: @charter + @pulse · knot='quipu-b3d75b2ccbcd' · ~610 B)"]

    L4 -->|"project_qloom(L2)"| L2 -->|"project_qloom(L0)"| L0
```

---

### Specimen 3: `qloom.service.release.manifest` — Trust-Partitioned Quipu $\rightarrow$ Qloom Synchronization

Generated by `tqr.triad.bridge.quipu_to_qloom_lattice()`, promoting `@T0` Quipu cords and `@table` rows into `@lattice` relations while diverting `@T2` `external_webhook` into `@vault` (`LAW_04`):

`QLOOM Specimen 3 — Trust-Partitioned Quipu to Qloom Synchronization`

```mermaid
flowchart LR
    SRC["🪢 Source QUIPU/1.0 (service.release.manifest · quipu-6eb44e7001bb)"]
    LAT2["@lattice: sources + cords (qc_1..qc_5 T0) + tbl_metrics_1 (3 rows)"]
    VLT2["@vault: blob v_quipu_1_external_webhook (tier=T2 · 43 B)"]
    PLS2["@pulse: focus ->t_ingest · pack=['!0: !G0 > Q# > T* > ZK0'] · knot='quipu-7e12d20b2e64'"]

    SRC -->|"@T0 cords & @table"| LAT2 --> PLS2
    SRC -. "@T2 subtree" .-> VLT2
```

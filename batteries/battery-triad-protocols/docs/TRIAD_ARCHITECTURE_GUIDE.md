---
type: Reference
title: "non-English text TQR: QUIPU × public-pack × QLOOM"
description: "non-English text (UA): 4-non-English text, non-English text Zero Coupling, non-English text, 4 non-English text API/CLI/SDK/MCP/REST."
tags: [tqr, triad, quipu, pack, qloom, architecture, serialization, handoff, sdk, examples]
status: stable
generated: { by: "agent:antigravity", at: "2026-11-15T00:25:00Z" }
verified:
  - { by: "human:pack", at: "2026-11-15T00:25:00Z" }
stale_after: "2027-05-22"
ccm_layer: L2
tqr_version: "2026.11.22"
---

# 🔺 non-English text TQR: `QUIPU/1.0` × `public-pack/4.0` × `QLOOM/1.0`

**non-English text TQR** — non-English text, non-English text stdlib-non-English text'non-English text (`tqr.quipu`, `pack`, `tqr.qloom`), non-English text'non-English text **`tqr.triad`**.

---

## 🗺️ non-English text (`Zero Cross-Coupling` + `tqr.triad`)

```mermaid
flowchart LR
    subgraph pack["⚡ pack (pack)"]
        SX["public-pack Atom v4.0: P-Q-B(D,M)-E · S1*F*S2 · 5 Laws (SLAW_01..05)"]
    end

    subgraph QUIPU["🪢 tqr.quipu (.quipu)"]
        QP["QUIPU/1.0 Data: @table · ^count/^sum · ~Z/~S · @T0..@T3 · 7 Laws (QLAW_01..07)"]
    end

    subgraph QLOOM["🧵 tqr.qloom (.qloom)"]
        QL["QLOOM/1.0 State Loom: 6 Planes (@charter..@pulse) · L0..L4 · 8 Laws (LAW_01..08)"]
    end

    subgraph BRIDGE["🔺 tqr.triad.bridge (Zero Cross-Coupling · 20-Law Verifier)"]
        B_SQ["public_pack() / public_pack()"]
        B_QQ["quipu_to_qloom_lattice() / qloom_to_quipu() (@T0/@T1 -> @lattice · @T2/@T3 -> @vault)"]
        B_AQ["public_pack() (@pack)"]
        B_VF["verify_triad(): parent == quipu-12hex Merkle Lineage"]
    end

    SX <-->|"Lossless Signal Table"| B_SQ <--> QP
    QP <-->|"Taint-Split Promotion"| B_QQ <--> QL
    SX -->|"Compressed Pulse"| B_AQ --> QL
    B_SQ & B_QQ & B_AQ --> B_VF
```

---

## 1. non-English text (4 non-English text)

### non-English text I: non-English text TQR (`quipu` battery, `ToolFilamentThread`, `public-pack v4.0`)
non-English text `~/.local/share/tqr/`:
1. **non-English text-non-English text:** `create_quipu_attestation()` non-English text `skills/quipu/scripts/quipu_core.py` non-English text `quipu-<12hex>` non-English text `Urton Z` (non-English text) / `Urton S` (non-English text).
2. **non-English text:** `ToolFilamentThread` non-English text `SynTexFormatter` non-English text `[-2, -1, 0, +1, +2]` non-English text `TaskState`.
3. **non-English text `public-pack Atom v4.0`:** non-English text AI Factory (`domains/public_pack/languages/syn_tex_hashmap.json`) non-English text `6,000` non-English text `60` non-English text (non-English text `100` non-English text, `0` non-English text; non-English text `SYN-4000` = `UUU`, non-English text `SYN-6000` = `zzz`) non-English text `syn_tex_transducer.py` non-English text.
4. **non-English text:** non-English text Gate 0 (`check_gate_0_invariants()`), non-English text `MAX_HOOK_OUTPUT_CHARS = 8_000` (`DOU-62577`), non-English text `ConcurrencyGate`, non-English text `lint_ste()` (ASD-STE100) non-English text `evaluate_progress()`.

### non-English text II: non-English text `GENERIC_GUIDES_2026` non-English text `QLOOM/1.0` (`.qloom`)
non-English text `GENERIC_GUIDES_2026` (`697` non-English text, `323` non-English text; non-English text. `artifacts/generic-guides-2026-ingestion/verification.md`) non-English text. non-English text **non-English text `QLOOM/1.0` (`tqr.qloom`)**, non-English text `quipu` non-English text `skill-breed` non-English text 6 non-English text (`@charter`, `@lattice`, `@weave`, `@contracts`, `@vault`, `@pulse`), 8 non-English text `LAW_01..LAW_08`, non-English text `L0..L4` (`project_qloom`) non-English text `=~ knot="quipu-<12hex>"` (`sample_qloom()` non-English text `quipu-43bf624bf0af`).

### non-English text III: non-English text — non-English text `QUIPU/1.0` non-English text `public-pack/4.0`
non-English text, non-English text:
- **`QLOOM/1.0` (`.qloom`)** non-English text, non-English text, non-English text, non-English text JSON/YAML/TOML.
- non-English text-non-English text **non-English text `QUIPU/1.0` (`.quipu`, `tqr.quipu`)**: non-English text JSON, non-English text `#`, non-English text `@table(...)` non-English text, non-English text-non-English text `^count`/`^sum(col)`/`^knots`, non-English text `~Z`/`~S`, non-English text `@T0..@T3`, non-English text (`MAX_ALIAS_EXPANSIONS = 1_024` non-English text CWE-776) non-English text 7 non-English text `QLAW_01..07`.
- non-English text **`public-pack Atom v4.0` non-English text pure-stdlib non-English text `pack`** (`pack`) non-English text (`6,000` non-English text JSON + non-English text `EMBEDDED_CORE_ENTRIES` non-English text `52` non-English text), non-English text `P-Q-B(D,M)-E` non-English text `S1 * F * S2` non-English text 5 non-English text `SLAW_01..05`.

### non-English text IV: non-English text `tqr.triad` non-English text'non-English text `tqr.triad` non-English text:
- **Zero Cross-Package Coupling:** non-English text Python non-English text `sys.modules`, non-English text-non-English text `tqr.{quipu,pack,qloom}` non-English text.
- **non-English text:**
  1. non-English text `tqr.quipu.codec._parse_table()` non-English text Top-Cord non-English text `^count`/`^sum(...)` non-English text `{` (non-English text `dump_quipu`), non-English text `}` (non-English text).
  2. non-English text `tqr.quipu.verifier.verify_quipu()` non-English text `MAX_QUIPU_DEPTH (32)`, `MAX_QUIPU_BYTES`, NUL-non-English text `QLAW_07_SAFETY_BOUNDS` (`verdict="SAFETY_VIOLATION"`).
  3. non-English text `public_pack()` non-English text `S1 * F * S2` non-English text `" * "`, non-English text `G*`.
  4. non-English text `pack` non-English text `SLAW_03_VALID_GRAMMAR_OPS` non-English text/non-English text (`!G0 >`).
  5. non-English text `tqr.qloom` non-English text-non-English text `@pack: [...]`, non-English text `quipu-43bf624bf0af`, non-English text.

---

## 2. non-English text: non-English text

| non-English text / non-English text | non-English text | non-English text |
| :--- | :--- | :--- |
| non-English text, non-English text, non-English text, non-English text, non-English text JSON/YAML/TOML | **`QUIPU/1.0`** (`.quipu`) | non-English text 1:1 non-English text JSON/Python + `#`-non-English text, `@table` non-English text, non-English text `^count`/`^sum`, `~Z`/`~S`, `@T0..@T3`, non-English text-CWE-776 non-English text SHA-256 `=~`. |
| non-English text, non-English text, non-English text `-83%..-91%` | **`public-pack/4.0`** (`pack`) | non-English text `6,000` non-English text (`60` non-English text) + non-English text fallback non-English text `52` non-English text + non-English text `P-Q-B(D,M)-E` non-English text `S1 * F * S2`. |
| non-English text `/swarm`, non-English text, non-English text data races non-English text prompt injection | **`QLOOM/1.0`** (`.qloom`) | non-English text `@charter`, `@lattice`, `@weave` (`ConcurrencyGate`), `@contracts` (`witness_argv`), `@vault` (`T2`/`T3`) non-English text `L0–L4`. |
| non-English text CI/CD non-English text: non-English text → non-English text | **non-English text** (`tqr.triad`) | non-English text `parent == quipu_knot`, non-English text `@T2/@T3` non-English text `@vault`, non-English text'non-English text `@pack` non-English text `20` non-English text. |

---

## 3. non-English text (non-English text `tqr`)

### non-English text 1. non-English text `QUIPU/1.0` (`.quipu`) — non-English text-non-English text

**non-English text 1non-English text (non-English text / non-English text — `public_pack`):**
non-English text `&ua_ovdp_tax ~Z @T0` (non-English text `*ua_ovdp_tax`), non-English text-non-English text `^knots="0M-1C-2D-5U" 125`, non-English text `^count=4`, `^sum(qty)=125`, `^sum(nominal_uah)=125000`, non-English text `~S @T2`:

```text
~= QUIPU/1.0 id="public_pack" mode=sealed

portfolio: "core_ua_sov_bonds"
tax_policy &ua_ovdp_tax ~Z @T0: {
  income_tax_pct: 0.0
  military_levy_pct: 0.0
  currency: "UAH"
}
applied_tax_policy: *ua_ovdp_tax
total_bonds ^knots="0M-1C-2D-5U": 125
holdings ~Z @T0: @table(isin:str, maturity:str, qty:int, nominal_uah:int, active:bool) ^count=4 ^sum(qty)=125 ^sum(nominal_uah)=125000 {
  "UA4000227193" | "2026-11-25" | 40 | 40000 | true
  "UA4000228043" | "2027-02-24" | 35 | 35000 | true
  "UA4000229116" | "2027-06-16" | 30 | 30000 | true
  "UA4000230254" | "2027-10-13" | 20 | 20000 | true
}
nbu_fx_feed ~S @T2: {
  source: "bank.gov.ua/api"
  usd_uah: 41.45
}

=~ knot="quipu-b586bb3463d4" sha256="b586bb3463d4a461fed01c0a6f3ace451eb8cc08cd2f1535fa440c065375341b" reconciled=true
```

**non-English text:**
- `verify_quipu()` → `VERIFIED` (`7/7` non-English text `QLAW_01..QLAW_07`, `0` non-English text, `cords=12`, `tables=1`, `anchors=1`, `alias_expansions=1`).
- `render_quipu_micro()` → `[QUIPU/1.0 id=public_pack mode=sealed knot=quipu-b586bb3463d4 u7=1110011] cords=12 tables=1 rows=4 S=1 T2+=1 Q^=125M-2C-5D-0U`.
- **non-English text 20 non-English text (`benchmark_quipu_vs_json`):** `2,033` non-English text indented JSON (`~508` non-English text) non-English text `1,432` non-English text compact JSON non-English text `827` non-English text `lax` (`~206` non-English text) / `983` non-English text `sealed` — non-English text **59.32%** non-English text pretty JSON non-English text **42.25%** non-English text compact JSON non-English text `roundtrip_exact = true`.
- **non-English text:**
  - *non-English text `40 -> 45` non-English text:* non-English text — `QLAW_01_MERKLE_SEAL` (`SHA-256 mismatch`) non-English text `QLAW_02_TOP_CORD_ARITHMETIC` (`Top Cord ^sum(qty)=125 disagrees with computed sum 130`).
  - *non-English text `~S` non-English text `~Z`:* non-English text `QLAW_05_SPIN_CONTAINMENT`.
  - *non-English text `@T0`-non-English text `@T2`-non-English text `*ext_fx`:* non-English text `QLAW_06_TAINT_NON_ESCALATION`.

**non-English text 1non-English text (non-English text-non-English text — `public_pack`):**
non-English text (`base_url: "https://example.org/"`, `webp_max_frames: 1`) non-English text `3` non-English text `^count=3 ^sum(chars)=8420`, non-English text `knot="quipu-9f95c239e865"` (`VERIFIED`).

---

### non-English text 2. non-English text `public-pack/4.0` (`pack`) — non-English text, non-English text embedded-non-English text

**non-English text 2non-English text (non-English text → `pack`):**
- non-English text: `"non-English text Gate 0 TQR, non-English text"` (`96` non-English text, `~14` BPE-non-English text).
- `SynTexTransducer.compile()` non-English text **`. !G0 > R? > MQ0`** (`16` non-English text, `~6` BPE-non-English text → non-English text **`6.0x`**, non-English text **`83.3%`**).
- non-English text `!A.#P01!` non-English text `decompose_quadruplet()`: `performative="!"` (non-English text), `quantifier="A."` (∀), `domain_router="#"` (non-English text 03), `morpheme="P01"`, `epistemic_suffix="!"` (non-English text); non-English text `!G0` non-English text `domain_router="!"`, `morpheme="G0"`.
- non-English text `pack` non-English text'non-English text, non-English text-non-English text (`wire_chars=224`, `total_steps=13`, `VERIFIED` non-English text `SLAW_01..SLAW_05` non-English text `6,000` non-English text):

```text
~= pack/4.0 id="pack"
@meta domain="pack"
@meta mode="bimodal"

@sig preflight: !0: !G0 > ;C2 > MQ0
@sig verify: !1: V* > V+ > C* > I= > UUU
@sig sufield: MediaWiki_SQL * Lock_Contention * Redis_Semantic_Cache
```

**non-English text 2non-English text (non-English text `S1 * F * S2`, embedded fallback non-English text):**
- `parse_sufield_triad("MediaWiki_SQL * Lock_Contention * Redis_Semantic_Cache")` non-English text `object_term="MediaWiki_SQL"`, `field_term="Lock_Contention"`, `tool_term="Redis_Semantic_Cache"`.
- non-English text JSON (`SynTexTransducer(use_embedded_only=True)`, `52` non-English text) `. !G0 > MQ0` non-English text `public_pack(..., strict_lexicon=True)` non-English text `VERIFIED`.
- Shell-non-English text'non-English text `@sig bad: $(whoami)` non-English text `SLAW_01_BIMODAL_CHARSET`; non-English text `!G0 >` non-English text `SLAW_03_VALID_GRAMMAR_OPS`.

---

### non-English text 3. non-English text `QLOOM/1.0` (`.qloom`) — non-English text 3 non-English text-non-English text (`public_pack`, `epoch=3`, `tier=L4`) non-English text `6` non-English text:
- `@charter`: non-English text ASD-STE100 non-English text `tokens<=2500 chars<=8000` (`ste_score = 100.0`).
- `@lattice`: non-English text `c1` (`Pillow save()...`) non-English text `superseded`, non-English text ADR-non-English text `c2` (`Ghostscript -dFirstPage=1 -dLastPage=1`) non-English text `supersedes: ->c1`.
- `@weave mode=share`: `t_fix_webp` non-English text `t_fix_exif` non-English text `active` non-English text, non-English text `R`/`W` (`pack/media/webp.py` non-English text `pack/media/exif.py`) non-English text (`concurrent_hazards_count = 0`), non-English text `t_pytest` non-English text `deps=[t_fix_webp, t_fix_exif]`.
- `@vault`: non-English text `v_eps_upload` non-English text `tier=T3`.

**non-English text:**
- non-English text `L4`-non-English text (`knot="quipu-362f22af0eb4"`) non-English text **`2,240` non-English text** (`~560` non-English text) non-English text **`5,015` non-English text** non-English text JSON AST — non-English text **`55.33%`**, non-English text **`6.857`** (`L_d=96.0`, `L_c=14.0`, `margin=82.0`, `GENUINE_PROGRESS`).
- non-English text (`project_qloom`): `L4 (2,240 non-English text. / ~560 non-English text.)` → `L2` non-English text **`1,855` non-English text. (`~463` non-English text.)** non-English text `superseded`/`@vault` → `L0` non-English text-non-English text **`754` non-English text. (`~188` non-English text.)** (`-66.3%` non-English text `L4`).
- non-English text `verify_qloom()`:
  1. non-English text `deps` non-English text `t_pytest` non-English text `ACTIVE` → `LAW_05_SPIN_AND_BERNSTEIN` non-English text `WRITE_READ_HAZARD` non-English text `('t_fix_webp', 't_pytest')` non-English text `'pack/media/webp.py'`.
  2. `witness_argv: ["bash", "-c", "pytest ..."]` → `LAW_03_SAFE_ARGV` (`uses shell command wrapper ['bash', '-c']`).
  3. non-English text `->v_eps_upload` non-English text `@contracts.requires` → `LAW_04_TAINT_LATTICE` (`depends on tainted T2/T3 entity ->v_eps_upload`).

---

### non-English text 4. non-English text (`QUIPU` × `public-pack` × `QLOOM` non-English text `tqr.triad`) — non-English text

1. **non-English text (`pack`):** `!0: !G0 > ;C2 > MQ0` non-English text `!1: V* > C+ > ZK0`.
2. **non-English text (`.quipu`):** non-English text `public_pack` non-English text `&gw_cfg ~Z @T0`, non-English text (`^count=3 ^sum(duration_ms)=245`) non-English text `osv_feed ~S @T2`, non-English text `knot="quipu-f9aa9254fc7d"`.
3. **non-English text (`quipu_to_qloom_lattice` + `public_pack`):**
   - `osv_feed` (`@T2`) non-English text `@vault` (`blob v_quipu_1_osv_feed tier=T2`).
   - non-English text `parent` non-English text `QLOOM`-non-English text (`tier=L3`) non-English text'non-English text **`parent="quipu-f9aa9254fc7d"`**.
   - non-English text `@pack` non-English text `public-pack`-non-English text, non-English text `knot="quipu-6e2118f678d5"`.
4. **non-English text (`qloom_to_quipu` + `public_pack`/`public_pack` + `verify_triad`):**
   - non-English text `QLOOM` non-English text `.quipu` (`knot="quipu-84033ca2dc2a"`), non-English text `vault` non-English text (`vault ~Z @T2`), non-English text `verify_triad()` non-English text `20` non-English text (`7` QLAW + `5` SLAW + `8` LAW) non-English text `lineage_linked = true`.
   - non-English text `parent="quipu-deadbeef0000"` non-English text `QLOOM` non-English text **`TRIAD_LINEAGE_MISMATCH`**.

---

## 4. non-English text

| non-English text | CLI (`bin/tqr`) | Python SDK (`TqrClient`) | MCP non-English text | FastAPI REST |
| :--- | :--- | :--- | :--- | :--- |
| **`QUIPU/2.0 & 1.0`** | `tqr quipu {sample,verify,from-json,to-json,micro,draw,bench,inventory,upgrade,downgrade,distill}` | `client.quipu.{loads,dumps,parse,dump,verify,from_json,to_json,micro,draw,benchmark,upgrade,downgrade,distill}` | `tqr_quipu_codec` | `POST /api/v1/quipu/{verify,convert}` |
| **`public-pack/4.0`** | `tqr pack {sample,compile,decompile,verify,lexicon}` | `pack{compile,decompile,translate,verify,decompose,parse_sufield,parse,dump}` | `public_pack` | `POST /api/v1/pack/{compile,decompile,verify}` |
| **`QLOOM/2.0 & 1.0`** | `tqr qloom {sample,verify,project,compile}` | `client.qloom.{verify,project,parse,dump}` | `tqr_qloom_verify` | `POST /api/v1/qloom/{verify,project}` |
| **`TRIAD`** | `tqr triad {demo,verify,public-pack,public-pack,quipu-to-qloom,qloom-to-quipu,registry}` | `client.triad.{public_pack,public_pack,quipu_to_qloom_lattice,qloom_to_quipu,public_pack,verify,registry}` | `tqr_triad_bridge` | `POST /api/v1/triad/{convert,verify,registry}` |

> **non-English text SQLite-non-English text (`TriadRegistryDB`) non-English text `~/.local/share/tqr/triad/`:** non-English text `.quipu`, `.qloom` non-English text `pack` non-English text owner-only SQLite-non-English text `private/triad_registry/triad_registry.sqlite` (`WAL + FTS5 + JSON1`, `0700`/`0600`) non-English text `knot`/`doc_id`/`FTS5` (non-English text `max_taint="T1"`), non-English text `parent -> knot` (`WITH RECURSIVE`) non-English text read-only SQL-non-English text (`tqr triad registry`).

> *non-English text v2:* non-English text `v1` non-English text `tqr.quipu` non-English text `tqr.qloom` non-English text **`QUIPU/2.0` (`10` non-English text `QLAW_01..10`, `draw`, non-English text `1.0↔2.0`, non-English text, non-English text-non-English text `parent`)** non-English text **`QLOOM/2.0` (`12` non-English text)** non-English text `1.0`.

- **non-English text:** [QUIPU_FORMAT_SPECIFICATION.md](./QUIPU_FORMAT_SPECIFICATION.md) · `public_pack` · [QLOOM_SPECIFICATION.md](./QLOOM_SPECIFICATION.md) · `QLOOM_QUIPU_GUIDE.md`
- **non-English text OKF:** `quipu_data_format.md` · `public_pack` · `qloom_state_dialect.md`
- **non-English text (`coding`):** `RB-COG-10: qloom-state-loom-protocol.md` · `RB-COG-11: public-pack`
- **SDD non-English text:** `public-pack/` · `generic-guides-2026-ingestion/`

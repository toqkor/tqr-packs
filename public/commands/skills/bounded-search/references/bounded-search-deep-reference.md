---
name: bounded-search
type: Skill
description: Token-capped search driver executing the mandatory 4-step bounded search funnel (Exist, How much, Which files, What) via structured `rg --json`, `rga --json`, and Two-Stage FTS5 -> Cold-Vault Markdown drill-down.
version: "3.0.0"
status: stable
tags:
  - tqr
  - search
  - bounded-search
  - ripgrep
  - ripgrep-all
  - token-saving
  - funnel
  - searchkit
  - cold-vault
  - context-protection
ccm_layer: core-harness
tqr_version: "2027.01.03"
generated:
  by: "agent:fast-search"
  at: "2026-12-15T21:15:00Z"
verified: []
stale_after: "2027-06-15"
metadata:
  icon: 🎯
disable-slash-command: true
---
## TQR Concept Contract

```yaml
routing:
  when:
    [
      search,
      rg,
      rga,
      ripgrep,
      ripgrep-all,
      grep,
      locate,
      find-symbol,
      code-investigation,
      document-search,
      cold-vault-drilldown,
      log-inspection,
      bounded-search,
      token-capped-search,
    ]
  reads:
    - okf/standards/bounded-search.md
  never_load:
    - okf/ccm-playbook.md
  tools: [run_command, read_file]
  computations:
    - src/tqr/search/fast_rg.py
    - harness/searchkit.py
  artifact: optional
```

# Skill: Bounded Search Funnel (`rg --json` + `rga --json` + Cold-Vault Drill-Down)

High-efficiency, token-conserving search protocol powered by `tqr.search.RgSearchEngine` (`rg` for code/text, `rga` for PDF/DOCX/EPUB/SQLite/archives) and `harness/searchkit.py`. Intercepts runaway context bloat, enforces Gate-0 path-jail and timeout invariants, and caps compact output at `<= 8,000` chars (`DOU-62577`).

---

## Core Problem: Search-Induced Context Pollution

Unbounded `grep -rn` or naive Python `rglob`/`read_text` scans flood the prompt window:
1. **Attention Saturation:** Hundreds of raw lines bury task constraints ("lost in the middle").
2. **Non-Code Blob Poisoning:** Minified JS, SVG paths, lockfiles, and raw binary dumps burn thousands of tokens.
3. **Blind Document Silos:** Standard `rg` ignores binary PDFs, DOCX, EPUBs, SQLite databases, and ZIP/TAR archives unless routed through `rga`.

---

## Tool Selection Matrix (`rg` vs `rga` vs Two-Stage FTS5)

| Target Corpus | Primary Engine | Fallback | Entrypoint |
| :--- | :--- | :--- | :--- |
| Source code, Markdown, YAML, JSON, logs | `rg` (`ripgrep --json`) | Pure-Python walker | `RgSearchEngine.bounded_search()` / `harness/searchkit.py` |
| PDF, DOCX, EPUB, SQLite, ZIP/TAR archives | `rga` (`ripgrep-all --json`) | Plain-text `rg` + warning | `RgSearchEngine.search_documents()` |
| Full-book cold vault after SQLite FTS5 hits | SQLite FTS5 -> `rg --json` | Pure-Python file drill | `RgSearchEngine.drill_cold_vault_files()` |

Prefer `rg` over legacy `grep`/`egrep`/`fgrep` for all text/code searches, and `rga` for PDF/DOCX/EPUB/SQLite/archives.

---

## Mandatory 4-Step Bounded Funnel (`rg --json` & `rga --json`)

```mermaid
flowchart TD
    A["Query / Pattern"] --> B["Step 1: Exist?<br/>rg --quiet (Exit 0 or 1)<br/>Tokens: 0"]
    B -->|Found| C["Step 2: How Much?<br/>rg --count-matches<br/>Tokens: ~5"]
    B -->|Not Found| Z["Abort / Pivot Query"]
    C -->|Count <= 50| D["Step 3: Which Files?<br/>rg --files-with-matches<br/>Tokens: ~50"]
    C -->|Count > 50| C1["Loud Warning<br/>Narrow with globs / symbol bounds"]
    C1 --> C
    D --> E["Step 4: What?<br/>rg --json / rga --json (capped)<br/>+ 100-line window read"]
    E --> F["Surgical Action / Edit"]
```

### Step 1: Exist? (Exit Code Only — `rg --quiet`)
```bash
python3 ~/src/tqr/harness/searchkit.py exists "RgSearchEngine" ~/src/tqr/src/tqr
rg --quiet -- "RgSearchEngine" ~/src/tqr/src/tqr
```
- **Python API:** `engine.exist(pattern, roots, globs=["*.py"], case_sensitive=False)`
- **Cost:** 0 tokens (boolean / exit code only).

### Step 2: How Much? (Count Matches — `rg --count-matches`)
```bash
python3 ~/src/tqr/harness/searchkit.py count "RgSearchEngine" ~/src/tqr/src/tqr
rg --count-matches --no-filename -- "RgSearchEngine" ~/src/tqr/src/tqr
```
- **Python API:** `engine.count(pattern, roots, globs=["*.py"], case_sensitive=False)`
- **Gate:** If total count `> 50`, narrow with `--glob=*.py`, directory scope, or `\b` word boundaries before reading content.

### Step 3: Which Files? (Locate Paths — `rg --files-with-matches`)
```bash
python3 ~/src/tqr/harness/searchkit.py locate "RgSearchEngine" ~/src/tqr/src/tqr
rg --files-with-matches -- "RgSearchEngine" ~/src/tqr/src/tqr
```
- **Python API:** `engine.files(pattern, roots, globs=["*.py"], max_files=25)`

### Step 4: What? (Structured `rg --json` / `rga --json` + Bounded Window)
Never dump raw verbose `rg --json` or `rga --json` streams directly into chat. Parse NDJSON via `RgSearchEngine`, cap hits/files/line-width, and render via `.to_compact_text(max_chars=8000)`:

```python
from tqr.search import RgSearchEngine, format_compact_results

engine = RgSearchEngine()

# Code / text bounded structured search (rg --json)
res = engine.bounded_search(
    "def bounded_search",
    "~/src/tqr/src/tqr",
    globs=["*.py"],
    max_matches=50,
    max_files=20,
    context_lines=1,
    max_filesize="25M",
    timeout_s=20.0,
)
print(format_compact_results(res, max_chars=8000))

# Rich documents & archives (rga --json; caching stays enabled for sqlite adapter; falls back to rg + warning if rga absent)
doc_res = engine.search_documents(
    "spaced repetition",
    "${TQR_COLD_ARCHIVE}",
    adapters=["poppler", "pandoc", "sqlite", "zip"],
    max_matches=30,
    max_files=15,
    timeout_s=30.0,
)
```

For inspecting an exact file region after locating a hit, read a bounded `<= 100`-line window:
```bash
python3 ~/src/tqr/harness/searchkit.py window ~/src/tqr/src/tqr/search/fast_rg.py --start 1 --count 100
```

---

## Two-Stage FTS5 -> Cold-Vault Full-Book Markdown Drill-Down

TQR corpus SQLite FTS5 databases (`var/indexes/*_fts.db`, opened read-only `?mode=ro`) index compact metadata and leading book excerpts (e.g. 5k–32k prefix windows) for millisecond recall across hundreds of books. When deeper full-book evidence past the FTS5 prefix is required, execute the Two-Stage Drill-Down:

```mermaid
flowchart LR
    Q["User Query"] --> S1["Stage 1: SQLite FTS5 (?mode=ro)<br/>Rank candidate books + extract exact md_path"]
    S1 --> P["Validated Cold-Vault Paths<br/>~/archive/tqr-cold/corpora/*.md"]
    P --> S2["Stage 2: RgSearchEngine.drill_cold_vault_files()<br/>Single batched rg --json over exact md_paths<br/>max_matches_per_file=5, context_lines=2"]
    S2 --> C["Compact Citations <= 8,000 chars"]
```

```python
from tqr.search import RgSearchEngine

engine = RgSearchEngine()
# md_paths collected from Stage-1 SQLite FTS5 metadata rows:
hits = engine.drill_cold_vault_files(
    "Method of Loci",
    md_paths=[
        "${TQR_COLD_ARCHIVE}/corpora/eloquence_library_converted_md/book_a.md",
        "${TQR_COLD_ARCHIVE}/corpora/science_and_humanities_converted_md/book_b.md",
    ],
    max_matches_per_file=5,
    context_lines=2,
    timeout_s=15.0,
)
```

Why Two-Stage beats scanning the full cold vault blindly:
1. **Stage 1 (FTS5)** narrows thousands of chapters to 3–10 high-relevance books in `< 5 ms`.
2. **Stage 2 (`drill_cold_vault_files`)** searches the full untruncated Markdown of only those exact files in one batched `rg --json` call with per-file caps (`max_matches_per_file=5`), CWE-22 path jailing, and `context_lines=2`.

---

## Gate-0 Caps, Security Invariants & Circuit Breakers

1. **Path Jail (CWE-22):** `RgSearchEngine` resolves every root and `md_path` via `Path.resolve()` and rejects any path escaping allowed base directories (`~/.config/tqr`, `~/archive/tqr-cold`, temp dir) with `PathJailError`.
2. **No Shell & No Flag Injection (CWE-78 / CWE-88):** Subprocesses use list-only argv (`shell=False`), `--flag=value` binding, and `--` before patterns.
3. **Explicit Timeouts (CWE-400):** `15 s` for stages 1–3 & drill-down, `20 s` for `bounded_search`, `30 s` for `search_documents`.
4. **Hard Output Caps (DOU-62577):**
   - Search hits cap: `50` lines (emits loud sentinel `[[search: output capped at 50; N+ more matches...]]`).
   - File window cap: `100` contiguous lines; line width cap: `250` bytes (`searchkit.py`) / `400` chars (`fast_rg.py`).
   - Compact summary cap: `<= 8,000` chars via `.to_compact_text(max_chars=8000)`.
5. **5-Whys Circuit Breaker:** After 3 consecutive zero-result searches, STOP probing, run 5-Whys analysis, and pivot to the domain router (`ccm/README.md`).
6. **Diagnostics:** Run `RgSearchEngine().doctor()` to inspect resolved paths and versions for `rg`, `rga`, `pandoc`, `pdftotext`, and `ffmpeg`.

---

## TQR Package Integration

Use `tqr.search.RgSearchEngine`, `tqr.batteries.bounded_search_query`, `harness/searchkit.py`, or the unified CLI (`tqr battery run bounded-search`). Always respect Gate-0 security invariants and `BypassSandbox: true` when invoking `gemini-env/bin/{rg,rga,python}` or accessing `~/archive/tqr-cold/`.

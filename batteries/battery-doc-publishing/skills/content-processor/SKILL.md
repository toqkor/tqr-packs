---
name: content-processor
type: Skill
description: Processing, conversion, and data extraction from Word, PDF, and image files within the pack content repository. Use when converting documents, extracting register data, or cleaning up bulk-processed files.
version: 1.0.0
status: stable
tags:
- pack
- content-processing
- docx
- pdf
- extraction
ccm_layer: domain-workflow
tqr_version: 2026.10.20
generated:
  by: human:pack
  at: '2026-09-05T22:24:00Z'
verified:
- by: human:pack
  at: '2026-10-18T08:00:00Z'
stale_after: '2027-04-18'
metadata:
  okf_version: '0.3'
  icon: ⚙️
---
# Content Processor Skill

This skill provides utilities for handling diverse file formats used in the pack project, focusing on data extraction and format normalization.

## Core Capabilities

### 1. Format Conversion & Volume Optimization
- Bulk convert DOCX files to other formats.
- Convert PDF documents to TXT or DOC for easier editing.
- **Volume Control:** Use **Mega-prompt 6** (Compression, Synthesis & Impact) from `PROMPTS_DB.md` to merge drafts (Golden Record) or compress text to fit volume quotas.
- Normalizing Markdown files into TSV/TXT registers.

### 2. Data Extraction & Bibliography
- Extract structured data from PDF registers (e.g., TRG registers).
- **Bibliography Processing:** Use **Mega-prompt 5** (Sanitary Bibliographic Protocol) to automatically format sources according to DSTU 8302:2015 and apply the "Encyclopedia Ban".
- **Reasoning:** For complex or unstructured files, utilize the **Sequential Thinking** MCP to formulate and verify extraction hypotheses before running scripts.
- **Regex Healing:** Apply patterns to fix PDF/OCR artifacts:
  - Hyphenation removal: `re.sub(r'([non-English text-non-English text...])-\s*\n\s*([non-English text-non-English text...])', r'\1\2', ...)`
  - Spaced word repair: `re.sub(r"([non-English text-non-English text-non-English text])\s+([non-English text-non-English text])\s+([non-English text-non-English text])", r"\1\2\3", ...)`
- **Heuristics:** Differentiate headwords from definitions using `invalid_head_starts` (countries, organizations) and `bad_endings` lists.
- **Direct Extraction:** Avoid converting tabular/structured PDFs to Markdown as an intermediate step; extract directly to TSV to prevent line-break lock-in.
- Pull images and assets from document files.
- Reconstruct registers from cleaned Markdown sources.

### 3. Workflow Support
- Prepare files for the `public-pack` workflow by ensuring they are in the correct format.
- Clean up artifacts from previous conversions.

### 4. RTF Processing (Legacy & Scientific Drafts)
- **Invariant (EXP-001):** For RTF documents containing formatting (author italics for wikilinks, bold headings, passport tables), NEVER pass raw RTF to `pypandoc` (unsupported code page 1251 error) and avoid `striprtf` (loses markup).
- **Mandatory Workflow:** Always pre-convert `.rtf` to `.docx` via headless LibreOffice before parsing:
  `libreoffice --headless --convert-to docx --outdir <tmp_dir> <file.rtf>`
  Then process the resulting `.docx` with `python-docx` or `pypandoc.convert_file(<path>, "mediawiki")`.
- **Plain Text Fallback:** Use `striprtf` strictly when plain unformatted text is required and all styles are discarded.

## Resources
- **Scripts:** Detailed script descriptions and usage patterns are in [processing.md](references/processing.md).
- **Location:** Most logic is now integrated into `pack/` sub-packages (`ai`, `automation`, etc.).

## Guidelines
- Before bulk processing, always test on a single file to ensure encoding (especially Cyrillic) is handled correctly.
- Prefer the CLI `pack pdf-to-txt` if available before reaching for standalone scripts.
- Ensure `python-docx` and `pypdf` are installed in the environment (managed by Conda/pip).

---

## 🛡️ TQR Package Integration
This skill operates strictly under the TQR framework and must always use the `tqr` Python package (`import tqr`, `from tqr import TqrClient`, or `tqr.batteries`) and the unified CLI (`tqr battery run content-processor`) for all subroutines, verification checks, and state transitions. Never bypass the `tqr` runtime or Gate 0 security invariants.

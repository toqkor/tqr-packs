---
type: Skill
name: visual-ui-review
title: "Visual Ui Review"
description: "Empirical visual UI review playbook using Playwright/browser DOM inspection, console/network error checks, WCAG contrast, responsive viewports, screenshot pixel-diff evidence, and TQRClient verification."
status: draft
tags: [tqr, skill, battery-os-dashboard]
generated: { by: "agent:tqr-pack-curator", at: "2026-12-25T22:30:00Z" }
verified: []
stale_after: "2027-06-25"
---

# Visual UI Review Playbook

## Purpose
Verify web, template, and frontend mutations empirically through rendered browser checks instead of inferring layout or styling correctness from static source code.

## Non-Negotiable Evidence Gate
A UI change MUST NOT be marked `approved` without empirical evidence across all five dimensions:
1. **Rendered DOM & Hydration:** Target nodes exist, interactive controls are visible and enabled, and no broken images (`naturalWidth === 0`) or clipped text occur.
2. **Console & Page Errors:** Zero uncaught `pageerror` events, zero `console.error` runtime exceptions, and zero unexpected `4xx`/`5xx` asset failures.
3. **Color Contrast & Readability:** Text and interactive controls meet WCAG AA contrast ratios (`>= 4.5:1` normal text, `>= 3.0:1` large text / UI focus indicators) across light and dark modes.
4. **Responsive Viewports:** Inspect at minimum desktop (`1440x900`), tablet (`768x1024`), and mobile (`375x812`); confirm zero horizontal overflow (`document.documentElement.scrollWidth <= window.innerWidth`).
5. **Screenshot & Visual Diff Evidence:** Capture before/after frames (e.g., via Playwright or `roster_engine.visual_diff.run_playwright_pair`) and evaluate pixel-diff ratio via `roster_visual_diff`.

## TQR SDK & Roster Engine Integration
Use `TQRClient` alongside `roster-engine` visual diff tools so every UI audit is harness-recorded:

```python
from tqr import TQRClient

client = TQRClient()
health = client.doctor()
review_notes = client.engineering_advisor(
    query="Verify UI diff threshold, contrast, and responsive overflow checks"
)
```

### `roster-engine` Visual Diff Check
1. Capture paired before/after screenshots (`run_playwright_pair(url, out_dir)` or Playwright script in `scratch/`).
2. Compare frames via MCP `roster_visual_diff(before_path=..., after_path=..., threshold=0.01)` (uses `compare_ppm_files` / `diff_rgba_buffers`).
3. Inspect `VisualDiffReceipt`: any unexpected diff above threshold or layout shift requires explicit screenshot attachment and fix before approval.

## Playwright Audit Checklist (Batch Script in `scratch/`)
Run one deterministic Playwright batch script with `gemini-env` (never inline `python -c`) that:
- Attaches `page.on("console", ...)` and `page.on("pageerror", ...)` listeners before `page.goto(..., wait_until="networkidle")`.
- Iterates viewports `[(1440, 900), (768, 1024), (375, 812)]`.
- Checks `scrollWidth <= innerWidth`, broken `<img>` elements, computed contrast on primary text/buttons, and saves full-page screenshots to `<appDataDir>/brain/<conv>/scratch/`.
- Outputs a compact JSON/YAML summary (never raw HTML or huge DOM dumps).

## Nested Parallel Execution (`depth <= 2`)
For multi-route applications, `visual-ui-reviewer` (`depth 1`) may fan out nested `flash` subagents (`depth 2`) over disjoint route slices or component/CSS files, then merge receipts into one verdict:
- `approved`: Zero console/page errors, zero overflow across all viewports, contrast verified, screenshots clean.
- `rejected`: Concrete layout/contrast/runtime defect observed (list route, viewport, selector, and evidence path).
- `needs_evidence`: Server unreachable, Playwright missing, or screenshots not yet captured.

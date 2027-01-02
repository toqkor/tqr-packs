---
type: Rule
title: "Modern Frontend Semantics, WCAG 2.1 AA, and DOM XSS Hygiene Rule"
description: "Require escapeHtml() and sanitizeUrl() on all dynamic workbench DOM strings, semantic HTML5 landmarks, and WCAG 2.1 AA contrast."
trigger: model_decision
globs: "**/server/**/*.py, **/ui/**/*.js, **/ui/**/*.html, **/ui/**/*.css"
status: draft
tags: [rule, battery, frontend, xss, wcag]
generated: { by: "agent:w12-agents-skills-mcp", at: "2026-12-25T13:00:00Z" }
verified: []
stale_after: "2027-06-25"
---

# Rule: Modern Frontend Semantics, WCAG 2.1 AA, and DOM XSS Hygiene Rule (`battery-os-dashboard`)

Require escapeHtml() and sanitizeUrl() on all dynamic workbench DOM strings, semantic HTML5 landmarks, and WCAG 2.1 AA contrast.

1. **Sanitize All Dynamic DOM Content (CWE-79):** Wrap dynamic strings with `escapeHtml()` and dynamic links with `sanitizeUrl()` before rendering.
2. **Forbid Raw Script Tags in Documentation:** Never embed raw HTML script elements inside Markdown docs or untrusted templates.
3. **Preserve Semantic Landmarks and Keyboard Navigation:** Use native buttons, accessible labels, focus states, and WCAG 2.1 AA contrast ratios.
4. **Bind Control-Plane UI to Loopback by Default:** Refuse non-loopback server binds unless an operator passes an explicit opt-in flag.
5. **Zero Local-Filesystem Coupling for Client-Only Privacy Tools:** Omit `<input type="file">`, `FileReader`, `showOpenFilePicker`/`showSaveFilePicker`, and `Blob`/`URL.createObjectURL` downloads unless explicitly requested; block OS file drag-and-drop (`dataTransfer.types` containing `"Files"`) while keeping explicit clipboard copy/paste.
6. **Zero-Overflow Across Mobile & Desktop (`1280px`), `pre` Containment & Visual Settle:** Verify `scrollWidth <= innerWidth` across `320px`, `360px`, `390px`, and `1280px` viewports with `position: static` on wrapped multi-row mobile headers (`<= 768px`), `min-width: 0; max-width: 100%` on grid/flex columns holding `<pre>`/`.code-out` (`overflow-x: auto; white-space: pre-wrap; overflow-wrap: anywhere; box-sizing: border-box`), calibrated below-fold `contain-intrinsic-size` (omitting primary `#anchor` targets), and `>= 500ms` settle after theme toggles before Playwright screenshots. On static hosts (such as GitHub Pages), serve `.well-known` JSON endpoints as flat extensionless/`.json` files rather than `*/index.html` directories that emit `text/html` soft-404s.
7. **CSP-Safe Declarative WebMCP, Same-Origin Telemetry & Recursive CI Audits:** On `form-action 'none'` pages, wire Declarative WebMCP `<form toolname="..." tooldescription="...">` with explicit `type="button"` controls and `submit` `e.preventDefault()`, asserting `0` `securitypolicyviolation` events in headless Chromium. Prefer same-origin JSON snapshots (refreshed via scheduled CI) over unauthenticated client-side `api.github.com` fetches (`60 req/hr/IP` `HTTP 403`) so CSP locks to `connect-src 'self'`/`'none'` and `trusted-types 'none'`. Audit all static pages with `sorted(root.rglob("*.html"))` and verify SHA-256 digests across every `.well-known/{agent-skills,skills}/index.json` manifest (emitting dual `digest` and `sha256` fields when legacy scanners are targeted).

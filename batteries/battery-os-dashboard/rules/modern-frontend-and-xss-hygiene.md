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

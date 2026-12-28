---
type: Reference
title: Modern Frontend & Web Architecture
description: Standards, responsive patterns, performance budgets, and accessibility guidelines for modern web development.
tags: [coding, frontend, css, html5, accessibility, web-standards]
status: stable
generated: { by: "antigravity", at: "2026-10-06T21:07:00Z" }
verified:
  - { by: "human:maintainer", at: "2026-10-06T21:07:00Z" }
stale_after: "2027-04-06"
ccm_layer: domain-guide
tqr_version: "2026.10.20"
---

# Modern Frontend & Web Architecture

This section provides actionable standards and architectural blueprints for building fast, accessible, and maintainable user interfaces.

---

## 📚 Guides & Specifications

* **[modern-frontend-standards.md](modern-frontend-standards.md):** Semantic HTML5, CSS Grid/Flexbox architecture, responsive component design, and Core Web Vitals optimization.
* **`SKILL: modern-frontend`:** Operational verification harness, automated DOM tag balancer, and pre-commit checklists.
* **`RULE: modern-frontend.md`:** Global invariants for semantic DOM hygiene, WCAG 2.1 AA accessibility, and anti-scraping.

---

## 🎯 Key Pillars

1. **Semantic HTML5:** Native landmark elements, strict heading hierarchy, and zero tag leaks.
2. **Modern CSS (Grid & Flexbox):** Two-dimensional grid scaffolding, component flex alignment, container queries, and design tokens via CSS variables. Zero legacy float/clearing hacks.
3. **Accessibility (WCAG 2.1 AA):** Descriptive `alt` attributes, keyboard accessibility (`:focus-visible`), and $\ge 4.5:1$ color contrast ratios.
4. **Performance & Core Web Vitals:** Fixed aspect ratios to eliminate CLS ($\le 0.1$), responsive images (`srcset`/`picture`), lazy loading, and sub-2.5s LCP.
5. **Client-Side Security:** HTML entity obfuscation for contact details and honeypot traps for form scrapers.

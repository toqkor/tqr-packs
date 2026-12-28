---
type: Standard
title: Modern Frontend Engineering Standards
description: Technical specifications for semantic HTML5, CSS layout systems, responsive typography, performance budgets, and accessibility compliance.
tags: [coding, frontend, standards, html5, css, wcag, core-web-vitals]
status: stable
generated: { by: "antigravity", at: "2026-10-06T21:07:30Z" }
verified:
  - { by: "human:maintainer", at: "2026-10-06T21:07:30Z" }
stale_after: "2027-04-06"
ccm_layer: standards
tqr_version: "2026.10.20"
---

# Modern Frontend Engineering Standards

## 1. Semantic DOM & Document Structure

- **Landmark Consistency:**
  Use `<header>`, `<nav>`, `<main>`, `<article>`, `<aside>`, and `<footer>` as primary top-level structuring blocks. Avoid nesting `<main>` within other landmarks.
- **Heading Order:**
  `<h1>` must represent the page's core subject. Subsections proceed strictly with `<h2>`, `<h3>`, etc. Never skip levels (e.g. `<h1>` directly to `<h4>`) for cosmetic sizing. Use CSS classes (`.text-sm`, `.heading-sub`) for visual styling.
- **Interactive Element Rules:**
  - `<button>`: Triggers an in-page action, modal, or form submission.
  - `<a>`: Navigates to a new URL, route, or anchor.
  - Never style links to look like non-clickable plain text without hover/focus feedback.

---

## 2. Layouts: Grid & Flexbox over Legacy Floats

- **Page & Grid Scaffolding:**
  ```css
  /* Responsive Auto-Fit Grid */
  .grid-layout {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(min(100%, 320px), 1fr));
    gap: clamp(1rem, 2vw, 2rem);
  }
  ```
- **Alignment & Linear Flow:**
  ```css
  /* Flexbox Centering & Gap */
  .flex-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 1rem;
    flex-wrap: wrap;
  }
  ```
- **Container Queries:**
  Use `@container` for components whose internal layout depends on their parent container's width rather than the viewport viewport size:
  ```css
  .card-wrapper {
    container-type: inline-size;
  }
  @container (min-width: 480px) {
    .card {
      display: flex;
      flex-direction: row;
    }
  }
  ```

---

## 3. Web Accessibility (WCAG 2.1 AA)

- **Alternative Text (`alt`):**
  Images providing information must describe that information concisely. Complex diagrams require extended descriptions via `aria-describedby` or adjacent text. Decorative graphics must declare `alt=""` or `aria-hidden="true"`.
- **Keyboard Navigation:**
  All interactive widgets must be operable via `Tab`, `Enter`, `Space`, and arrow keys where appropriate.
  ```css
  :focus-visible {
    outline: 2px solid var(--focus-ring-color, #2563eb);
    outline-offset: 2px;
  }
  ```
- **Contrast Ratios:**
  - Standard text: Minimum $4.5:1$ contrast against background.
  - Large text ($\ge 18\text{pt}$ or $\ge 14\text{pt}$ bold): Minimum $3:1$ contrast.
  - UI components & icons: Minimum $3:1$ contrast against adjacent colors.

---

## 4. Core Web Vitals & Asset Strategy

- **Cumulative Layout Shift (CLS $\le 0.1$):**
  Always define explicit width/height attributes or CSS `aspect-ratio` on images, videos, and embedded iframes to reserve rendering space before assets download:
  ```css
  .responsive-media {
    width: 100%;
    height: auto;
    aspect-ratio: 16 / 9;
  }
  ```
- **Largest Contentful Paint (LCP $\le 2.5\text{ s}$):**
  Optimize the critical rendering path. Preload primary above-the-fold assets and use modern compressed formats (`.avif`, `.webp`, SVG).
- **Interaction to Next Paint (INP $\le 200\text{ ms}$):**
  Break long tasks ($> 50\text{ ms}$) into micro-tasks using `setTimeout(..., 0)` or `scheduler.yield()` to keep UI responsive.

---

## 5. Agentic Web Discovery & Static Hardening Cross-Link

- For `llms.txt`, `auth.md`, RFC 9727 `api-catalog`, ARD, MCP/A2A cards, WebMCP (`navigator.modelContext`), content-addressed SRI (`?v=<sha256_10>`), and Lighthouse `100/100` checklists, read [`okf/standards/agent-readiness-and-static-web-hardening.md`](../../../okf/standards/agent-readiness-and-static-web-hardening.md).

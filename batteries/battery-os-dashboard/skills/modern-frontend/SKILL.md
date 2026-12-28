---
type: Skill
name: modern-frontend
title: "Modern Frontend"
description: "Modern Frontend Engineering, Web Standards, Responsive CSS (Grid/Flexbox/Container Queries), Semantic HTML5, WCAG 2.1 AA Accessibility, and Core Web Vitals Optimization."
status: draft
tags: [tqr, skill, battery-os-dashboard]
generated: { by: "agent:tqr-pack-curator", at: "2026-12-25T22:30:00Z" }
verified: []
stale_after: "2027-06-25"
---

# Modern Frontend Engineering & Web Standards

## Overview

Comprehensive engineering guide and verification harness for building, auditing, refactoring, and optimizing modern web user interfaces. Covers semantic HTML5, modern CSS architecture (Grid, Flexbox, Container Queries, CSS Variables), accessibility (WCAG 2.1 AA/AAA), performance (Core Web Vitals), and client-side security.

---

## When to Use This Skill

- When designing or refactoring UI components, landing pages, or portals.
- When auditing or fixing broken HTML/CSS layouts, responsive glitches, or visual overflow.
- When modernizing legacy layouts (eliminating `float`, `table` layouts, or vendor hacks) into CSS Grid and Flexbox.
- When conducting accessibility (a11y) audits, adding missing `alt` attributes, ARIA roles, or keyboard navigation.
- When optimizing Core Web Vitals (Largest Contentful Paint, Interaction to Next Paint, Cumulative Layout Shift).
- When integrating email/contact anti-scraping protections or client-side form validations.
- When validating HTML/DOM structures for unclosed tags, parser quirks, or CMS template conflicts.

---

## 🛠️ Core Engineering Workflows

### 1. Semantic HTML5 & DOM Tree Verification

Always structure content hierarchically:
- **Landmarks:** `<header>`, `<nav>`, `<main>`, `<article>`, `<aside>`, `<footer>`.
- **Headings:** Single logical `<h1>`, sequential `<h2>`, `<h3>` without skipping levels.
- **Lists:** Clean `<ul>`/`<ol>` wrappers; never inject naked `<li>` elements.
- **Zero-Indent Rule in CMS/Wiki:** In templated or wikitext engines (MediaWiki), ensure line-starts have 0 indentation spaces to prevent `<pre>` code block injection.

#### DOM Balance Validator Script
Run deterministic verification to ensure zero tag mismatches:
```python
import re


def verify_tag_balance(html_text: str, tags=("div", "article", "section", "p")):
    for tag in tags:
        opens = len(re.findall(rf"<{tag}\b[^>]*>", html_text, re.IGNORECASE))
        closes = len(re.findall(rf"</{tag}>", html_text, re.IGNORECASE))
        assert opens == closes, f"Mismatch in <{tag}>: {opens} opened vs {closes} closed."
    print("✅ All container tags strictly balanced.")
```

---

### 2. Modern CSS Architecture: Grid, Flexbox & Tokens

#### CSS Grid for 2D Layouts (Page Scaffolding & Responsive Cards)
```css
.card-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
  gap: 1.5rem;
  align-items: stretch;
}
```

#### Flexbox for 1D Layouts (Headers, Buttons, Media Objects)
```css
.media-card {
  display: flex;
  align-items: flex-start;
  gap: 1.25rem;
}

@media (max-width: 640px) {
  .media-card {
    flex-direction: column;
  }
}
```

#### Container Queries for Truly Modular Components
```css
.article-container {
  container-type: inline-size;
}

@container (min-width: 500px) {
  .article-card {
    display: grid;
    grid-template-columns: 200px 1fr;
    gap: 1.5rem;
  }
}
```

#### CSS Variables & Design Tokens
```css
:root {
  --color-brand-primary: #0e3a64;
  --color-brand-accent: #f89c33;
  --color-surface: #ffffff;
  --color-text-main: #1f2937;
  --color-text-muted: #4b5563;
  --radius-md: 8px;
  --shadow-sm: 0 1px 3px rgba(0, 0, 0, 0.1);
  --shadow-md: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
  --transition-default: 150ms ease-in-out;
}
```

---

### 3. Web Accessibility (WCAG 2.1 AA Compliance)

1. **Non-Text Content (`alt` attributes):**
   - Content image: `<img src="..." alt="  ">`
   - Decorative image: `<img src="..." alt="" aria-hidden="true">`
2. **Color Contrast:**
   - Text against background must meet at least **4.5:1** (normal text) and **3:1** (large text / headings).
3. **Keyboard & Focus State:**
   - Every interactive element must be reachable by `Tab` and show a distinct focus ring:
     ```css
     :focus-visible {
       outline: 2px solid var(--color-brand-accent);
       outline-offset: 2px;
     }
     ```
4. **Accessible Forms:**
   - Associate inputs with labels using `<label for="field-id">Label</label>`.
   - Never rely solely on placeholder text for form fields.

---

### 4. Performance & Core Web Vitals Optimization

1. **Cumulative Layout Shift (CLS $\le 0.1$):**
   - Always declare explicit `width` and `height` or `aspect-ratio` on images, iframes, and media cards:
     ```css
     img {
       max-width: 100%;
       height: auto;
       aspect-ratio: 16 / 9;
       object-fit: cover;
     }
     ```
2. **Largest Contentful Paint (LCP $\le 2.5\text{ s}$):**
   - Preload above-the-fold hero images: `<link rel="preload" as="image" href="...">`.
   - Use `loading="lazy"` on all below-the-fold media.
3. **Interaction to Next Paint (INP $\le 200\text{ ms}$):**
   - Yield the main thread during heavy operations using `requestIdleCallback` or web workers.
   - Debounce rapid resize and scroll event handlers.

---

### 5. Client-Side Security & Anti-Scraping Patterns

1. **XSS Prevention:**
   - Never inject untrusted HTML without sanitization via `DOMPurify.sanitize(dirtyHtml)`.
2. **Contact Email Obfuscation (Bot-Proofing):**
   - Convert public email addresses to HTML decimal entities:
     ```python
     def obfuscate_email(email: str) -> str:
         return "".join(f"&#{ord(c)};" for c in email)
     ```
3. **Honeypot Trap for Contact Forms:**
   - Hidden input trap that human users cannot see or fill, but automated scrapers populate:
     ```html
     <div style="position: absolute; left: -9999px; display: none;" aria-hidden="true">
       <label for="honeypot_field">Leave this empty</label>
       <input type="text" id="honeypot_field" name="website_url" tabindex="-1" autocomplete="off">
     </div>
     ```

---

## 📋 Pre-Commit Frontend Verification Checklist

- [ ] Semantic landmarks (`<header>`, `<main>`, `<footer>`, `<article>`) correctly applied.
- [ ] Heading hierarchy (`<h1>` $\to$ `<h2>` $\to$ `<h3>`) valid with zero skipped levels.
- [ ] Tag stack is 100% balanced (no unclosed tags, no duplicate closing tags).
- [ ] No leading whitespace on lines if deployed to wikitext/CMS engines.
- [ ] CSS uses Grid/Flexbox/Container Queries with zero legacy `float`/clearing hacks.
- [ ] All images have descriptive `alt` attributes and explicit aspect ratio or dimensions.
- [ ] Interactive elements are fully keyboard navigable with visible `:focus-visible`.
- [ ] Contrast ratios meet WCAG 2.1 AA ($\ge 4.5:1$).
- [ ] Public email addresses obfuscated against scrapers.

---

## 🛡️ TQR Package Integration
This skill operates strictly under the TQR framework and must always use the `tqr` Python package (`import tqr`, `from tqr import TQRClient`, or `tqr.batteries`) and the unified CLI (`tqr battery run modern-frontend`) for all subroutines, verification checks, and state transitions. Never bypass the `tqr` runtime or Gate 0 security invariants.

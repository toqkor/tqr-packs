---
type: Standard
title: "Prompting 2.0: Anti-Shouter & Positive Contract Standard"
description: "Vendor-agnostic prompting standard replacing ALL-CAPS shouter directives with positive behavioral contracts, rationale-backed rules, and Why/How episodic memory."
tags: [linguistics, prompting-2-0, anti-shouter, unhobble, memory]
status: stable
generated: { by: "corp-vp-knowledge-editorial_corpus", at: "2026-12-12T22:30:00Z" }
verified: [{ by: "process:sdd-track4", at: "2026-12-12T22:30:00Z" }]
stale_after: "2027-06-12"
x-tqr-domains: ["linguistics", "commands"]
---

# Prompting 2.0: Anti-Shouter & Positive Contract Standard

## 1. Anti-Shouter Rule
Modern reasoning models treat repeated ALL-CAPS imperatives (`CRITICAL`, `NEVER`, `MANDATORY`, `ALWAYS`) and exclamation marks as noisy token bloat rather than stronger constraints.
- **Replace shouter emphasis** with crisp, positive contracts and deterministic enforcement (`PreToolUse` / `Stop` hooks, schemas, linters).
- **State the invariant and consequence** in one sentence instead of repeating prohibitions across L0–L3 files.
- **Audit target:** `tqr audit --unhobble` flags dense shouter directives so `AGENTS.md` stays `<= 2,000` tokens and `rules/` stays `<= 20,000` tokens.

## 2. Positive Behavioral Framing
| Anti-Pattern (Shouter) | Prompting 2.0 (Contract) |
| :--- | :--- |
| `NEVER USE shell=True OR YOU WILL FAIL!` | `Pass list[str] arguments to subprocess.run(..., shell=False).` |
| `ALWAYS READ THE WHOLE FILE FIRST!` | `Locate target symbols with rg, then read_file only the relevant line range.` |

## 3. Why / How Episodic Memory Structure
When recording lessons or rules in OKF experiences or domain docs, separate:
- **What & Why:** The failure mode, invariant, or architectural rationale (prevents cargo-culting when models improve).
- **How:** The concrete check, command, or schema that verifies the invariant today.
- **Expiry (`stale_after`):** Every heuristic rule carries a review date so obsolete scaffolding can be retired cleanly.

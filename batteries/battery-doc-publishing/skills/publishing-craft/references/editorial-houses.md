---
type: Reference
title: Editorial House Profiles & Diataxis Constraints
description: Detailed stylistic contracts, sentence metrics, and anti-patterns for the six pre-AI editorial house profiles used by publishing-craft.
tags: [tqr, publishing-craft, editorial-houses, diataxis, reference]
status: stable
verified:
  - { by: "human:pack", at: "2026-11-28T21:00:00Z" }
stale_after: "2027-05-28"
tqr_version: "2026.11.28"
---

# Editorial House Profiles (`kr | oreilly | nostarch | pragprog | pack | ste`)

## 1. `kr` — Kernighan & Ritchie Austerity
- **Quadrant**: `reference`
- **Voice**: Sparse, declarative, zero adjectives where a type or bound suffices.
- **Structure**: Signature -> Preconditions -> Return/Error contract -> Minimal complete example -> Edge cases.
- **Avoid**: Motivational intros, metaphors, or repeating what the signature already states.

## 2. `oreilly` — O'Reilly Architecture & Narrative
- **Quadrant**: `explanation`
- **Voice**: Experienced systems engineer explaining trade-offs to a peer.
- **Structure**: Operational friction -> Mental model -> Trade-off matrix -> Production failure story -> "When NOT to Use".
- **Target Cadence**: Provost burstiness `sigma` between `4.0` and `5.5`.

## 3. `nostarch` — No Starch Hands-On Pedagogy
- **Quadrant**: `explanation` / guided lab
- **Voice**: Curious, direct, concrete-before-abstract; shows the machine behavior first, then names the theory.
- **Structure**: Real artifact/command -> Observed output -> Why the system behaved that way -> Next experiment.
- **Avoid**: Condescension ("simply", "obviously", "just") or skipping intermediate steps.

## 4. `pragprog` — Pragmatic Programmers
- **Quadrant**: `how-to`
- **Voice**: Actionable, orthogonal, receipt-driven.
- **Structure**: Goal & preconditions -> Numbered steps with exact commands -> Verification receipt -> Rollback path.
- **Avoid**: Unverified "should work" steps without an explicit check command.

## 5. `pack` — *non-English text* (Ukrainian Encyclopedic)
- **Quadrant**: `reference` / bilingual encyclopedic
- **Voice**: Normative, impersonal-precise Ukrainian without Russianisms or English calques.
- **Structure**: Canonical headword (`uk` + `en`) -> Classification -> Core definition -> Mechanism/History -> Verified sources.
- **Avoid**: Slang, unverified dates, or passive *«non-English text»* chains where active verbs fit.

## 6. `ste` — ASD-STE100 Simplified Technical English
- **Quadrant**: `spec-ste`
- **Voice**: Strict controlled vocabulary; one word = one meaning; active imperative.
- **Rules**: Procedures <= 20 words/sentence; descriptions <= 25 words/sentence; one instruction per sentence; no idioms or multi-noun clusters > 3 words.

---
type: Skill
name: implement
title: "Implement"
description: "Implement a piece of work based on a spec or set of tickets."
status: draft
tags: [tqr, skill, battery-sdd]
generated: { by: "agent:tqr-pack-curator", at: "2026-12-25T22:30:00Z" }
verified: []
stale_after: "2027-06-25"
---

# Implement

Implement the work described by the user in the spec or tickets.

If the user passes a ticket reference, fetch it from the issue tracker and state its title before starting. If the reference is ambiguous, ask.

Call the Skill tool with "tdd" where possible, at pre-agreed seams.

Run typechecking regularly, single test files regularly, and the full test suite once at the end.

Once done, call the Skill tool with "code-review" to review the work.

Commit your work to the current branch.

## TQR Package Integration
Execute under the `tqr` Python package (`from tqr import TQRClient`) and `tqr battery run implement`.

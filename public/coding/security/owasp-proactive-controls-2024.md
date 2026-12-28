---
type: Reference
title: OWASP Top 10 Proactive Controls (2024 Reference)
description: Clean Markdown extraction of OWASP Top 10 Proactive Controls for secure software architecture and design.
tags:
- tqr
- coding
- security
- owasp
- proactive-controls
status: stable
generated:
  by: process:tqr-import-pipeline
  at: '2026-11-14T21:20:00Z'
verified:
- by: human:maintainer
  at: '2026-11-14T21:20:00Z'
stale_after: '2027-05-14'
ccm_layer: L3
tqr_version: 2026.11.13
---

# OWASP Top 10 Proactive Controls (2024)

The OWASP Top 10 Proactive Controls 2024 is a list of security techniques every software architect and developer should know and heed. The main goal of this document is to provide concrete, practical guidance that helps developers build secure software. These techniques should be applied proactively at the early stages of software development to ensure maximum effectiveness.

Please note that while complying with best proactive practices will reduce the chance of a vulnerability being in your code, there is no guarantee that code is security-bug free. And that’s okay: You have to break an egg to make an omelet — the only way of not introducing any security bugs is not to code at all. We accept that while striving to prevent as many security issues as possible.

## How this List Was Created

This list was originally created by the current project leads with contributions from several volunteers. The document was then shared globally so even anonymous suggestions could be considered. Hundreds of changes were accepted from this open community process.

## Security Controls

The description of each control has the same structure. The control itself has an unique name preceded by the control number: **Cx: Control Name**, e.g., *C1: Implement Access Control*.

Each control has the same sections:

- **Description**: A detailed description of the control including some best practices to consider.

- **Threat(s):** A threat or threats that this control counters.

- **Implementation**: Best practices and examples to illustrate how to implement each control.

- **Vulnerabilities Prevented**: List of prevented vulnerabilities or risks addressed (OWASP TOP 10 Risk, CWE, etc.)

- **References**: List of references for further study (OWASP Cheat sheet, Security Hardening Guidelines, etc.)

- **Tools**: Set of tools/projects to easily introduce/integrate security controls into your software.

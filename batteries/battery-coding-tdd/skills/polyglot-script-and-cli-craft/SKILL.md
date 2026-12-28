---
type: Skill
name: polyglot-script-and-cli-craft
title: "Polyglot Script And Cli Craft"
description: "Author production-grade Python, Rust, Bash 5+, POSIX sh, and C scripts and CLIs using domains/coding/{python,rust,shell,cs-fundamentals}, sansio/rust/posix blueprints, tqr_security_gate, and tqr_engineering_advisor."
status: draft
tags: [tqr, skill, battery-coding-tdd]
generated: { by: "agent:tqr-pack-curator", at: "2026-12-25T22:30:00Z" }
verified: []
stale_after: "2027-06-25"
---

# Polyglot Script and CLI Craft Skill

Ad-hoc scripts fail silently on whitespace filenames, partial reads, unbounded subprocesses, and tangled I/O. Use this skill to build deterministic, testable, security-gated scripts and CLIs across Python, Rust, Bash 5+, POSIX `sh`, and C.

## Quick Execution (CLI, Python SDK, MCP)

- **CLI**:
  ```bash
  tqr advise --topic "sans-io cli and subprocess safety" --json
  tqr battery run security-gate --target path/to/script.py --json
  tqr battery run classic-tdd --target path/to/tests/ --json
  ```
- **Python SDK (`tqr`)**:
  ```python
  from tqr import TQRClient

  client = TQRClient()
  advice = client.batteries.run("engineering-advisor", topic="posix sh vs bash5 cli")
  sec = client.batteries.run("security-gate", target="src/cli.py")
  ```
- **MCP Tools**:
  - `tqr_engineering_advisor` — select language-appropriate concurrency, error-handling, and ABI patterns.
  - `tqr_security_gate` — scan for CWE-78 command injection, unsafe temp files, missing timeouts, and secret leaks.

---

## Language Routing & Reference Blueprints

| Target Runtime | Normative Corpus | Reference Blueprint |
| :--- | :--- | :--- |
| **Python 3.11+** | `domains/coding/python/` | `domains/coding/examples/sansio_pipeline_and_cli/` |
| **Rust** | `domains/coding/rust/` | `domains/coding/examples/rust_and_posix_blueprints/` |
| **Bash 5+ / POSIX sh** | `domains/coding/shell/` | `domains/coding/examples/rust_and_posix_blueprints/` |
| **C (Systems / ABI)** | `domains/coding/cs-fundamentals/05-c-systems-and-abi-craft.md` | `domains/coding/cs-fundamentals/02-machine-architecture-and-memory.md` |

---

## 5-Step Production CLI & Script Workflow

1. **Choose the Right Runtime**:
   - Use **POSIX `sh`** for minimal init/container glue with zero Bashisms (`#!/bin/sh`, `set -eu`, `"$var"` quoting, `printf` instead of `echo`).
   - Use **Bash 5+** only when associative arrays, `mapfile`, or `pipefail` are required (`#!/usr/bin/env bash`, `set -euo pipefail`, `IFS=$'\n\t'`).
   - Use **Python** for structured parsing, HTTP APIs, and Sans-I/O pipelines (`list[str]` subprocess args, explicit timeouts, typed `dataclasses`).
   - Use **Rust** or **C** when latency, memory layout, zero-copy I/O, or static single-binary distribution matters.
2. **Separate Pure Core from I/O Shell (Sans-I/O)**:
   - Keep parsing, state transitions, and formatting in pure functions with zero filesystem or network calls, modeled on `sansio_pipeline_and_cli/`.
   - Push `stdin`/`stdout`, signal handling, exit codes, and `subprocess` calls to a thin CLI entrypoint.
3. **Enforce Unix & Security Invariants**:
   - Quote every expansion, pass `--` before user-supplied paths, and use `mktemp -d` with `trap` cleanup.
   - In Python, pass `list[str]` to `subprocess.run` (never invoke a shell string) and set `timeout=15..30` on all network calls.
   - In C/Rust, validate buffer bounds, check every syscall return value, and handle `EINTR`/partial writes.
4. **Drive with Classic TDD (Red -> Green -> Refactor)**:
   - Write a failing test covering edge inputs (empty stdin, spaces/newlines in filenames, non-zero exit propagation) before implementing.
5. **Run the Security & Quality Gates**:
   - Run `tqr battery run security-gate` (or `tqr_security_gate`), `shellcheck` for shell scripts, `cargo clippy` for Rust, or `pytest` for Python before sealing.

## When NOT to Use

- Do not write a shell script when the logic needs JSON/YAML parsing, nested data structures, or retries with backoff; use Python or Rust instead.
- Do not write raw C for user-facing text CLIs when Rust or Python eliminates memory-safety risk with negligible overhead.

## Canonical References

- **Shell Corpus**: `domains/coding/shell/01-posix-vs-bash5-idioms.md`
- **Unix Streams**: `domains/coding/shell/02-unix-streams-pipelines-and-cli-craft.md`
- **Rust Ownership & Async**: `domains/coding/rust/01-ownership-lifetimes-and-interior-mutability.md`

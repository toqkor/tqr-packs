---
type: Reference
title: Sans-I/O Pipeline & CLI Lab — Framing State Machine, Lazy Itertools, Sysexits CLI
description: Self-contained Python reference lab demonstrating Sans-I/O protocol framing, lazy generator/itertools aggregation, and an argparse CLI with POSIX sysexits codes.
tags:
- tqr
- coding
- sans-io
- generators
- cli
- examples
status: stable
generated:
  by: agent:antigravity
  at: '2026-11-28T23:43:00Z'
verified:
- by: agent:antigravity
  at: '2026-11-28T23:43:00Z'
stale_after: '2027-05-28'
ccm_layer: L3
tqr_version: '2026.11.28'
---

# Sans-I/O Pipeline & CLI Lab

Demonstrates strict separation of protocol state, streaming data transformation, and OS/CLI I/O:

- **Sans-I/O Protocol (`sansio_lab/protocol.py`)**: `FrameDecoder` and `encode_frame` implement a 4-byte big-endian length-prefixed framing state machine (`READING_HEADER` -> `READING_PAYLOAD` -> `CLOSED` / `FAILED`) with zero socket or file I/O.
- **Lazy Pipeline (`sansio_lab/pipeline.py`)**: Streaming generator + `itertools` (`groupby`, `islice`) pipeline that decodes arbitrary byte chunks into `MetricEvent` records and computes per-service summaries in bounded memory.
- **CLI (`sansio_lab/cli.py`)**: `argparse` entrypoint returning standard `<sysexits.h>` exit codes (`0`, `64`, `65`, `66`, `70`) and invoking child processes only via argument lists (`subprocess.run([...])`).

## Running Tests

```bash
pytest tests/
```

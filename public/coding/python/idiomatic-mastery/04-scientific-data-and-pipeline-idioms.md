---
type: Reference
title: Scientific Data & Pipeline Idioms
description: Vectorized NumPy/Pandas/Polars idioms, avoiding .iterrows(), chunked streaming, Parquet/Arrow, SQLite WAL analytics, and reproducibility.
tags: [python, numpy, pandas, polars, parquet, arrow, sqlite, pipelines]
status: stable
generated: { by: "agent:antigravity", at: "2026-11-28T21:00:00Z" }
verified:
  - { by: "human:maintainer", at: "2026-11-28T21:00:00Z" }
stale_after: "2027-05-28"
ccm_layer: L2
tqr_version: "2026.11.28"
---

# Scientific Data & Pipeline Idioms

A Python ETL job iterates over 2 million rows with `df.iterrows()`, takes 18 minutes, and then crashes with `MemoryError` when loading a 4 GB CSV into memory at once. Meanwhile, a parallel SQLite analytics writer hits `OperationalError: database is locked`, and a Monte Carlo simulation produces different results on every CI run.

## 1. Vectorization Over `.iterrows()` & Reproducible RNG

Python `for` loops and `.iterrows()` pay per-row interpreter and `Series` boxing overhead (often 100x–500x slower than vectorized C/SIMD kernels). Replace row loops with NumPy/Pandas/Polars vectorized expressions, and always use explicit `np.random.default_rng(seed)` instead of global `np.random.seed()`.

```python
from __future__ import annotations

import numpy as np


def simulate_risk_adjusted_returns(
    prices: np.ndarray,
    fee_bps: float = 5.0,
    seed: int = 20261128,
) -> tuple[np.ndarray, float]:
    """Vectorized log-returns + reproducible bootstrap Sharpe estimate."""
    if prices.ndim != 1 or prices.size < 2:
        raise ValueError("prices must be a 1D array with at least 2 observations")

    log_ret = np.diff(np.log(prices)) - (fee_bps / 10_000.0)
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, log_ret.size, size=(500, log_ret.size))
    boot_means = log_ret[idx].mean(axis=1)
    return log_ret, float(np.percentile(boot_means, 5))
```

## 2. Chunked Streaming & Columnar Formats (Parquet / Arrow)

| Format / Pattern | Memory Profile | Read Speed | Best For |
| :--- | :--- | :--- | :--- |
| **CSV (`read_csv`)** | High (full parse + string copies) | Slow | Human-readable exchange only |
| **Chunked Streaming** | $O(\text{chunk\_size})$ bounded | Medium | Filtering/aggregating multi-GB logs |
| **Parquet / Apache Arrow** | Zero-copy columnar + predicate pushdown | 10x–50x faster | Analytical storage, Polars `scan_parquet` |

* **Polars lazy execution:** `pl.scan_parquet("events/*.parquet").filter(pl.col("status") == 200).group_by("service").agg(pl.len()).collect()` pushes predicates and projections down to Parquet row groups before allocating memory.
* **Pandas anti-patterns to ban:** `.iterrows()`, chained indexing (`df[df["a"] > 0]["b"] = 1`), and `df.append()` inside loops (collect chunks in a `list` and call `pd.concat(chunks)` once).

## 3. SQLite WAL Mode for Local Analytics & Pipelines

Default SQLite journal mode (`DELETE`) blocks readers during writes. Enabling **WAL (Write-Ahead Logging)** allows concurrent readers alongside a single writer, plus `synchronous=NORMAL` and bounded `busy_timeout` dramatically boost pipeline throughput.

```python
from contextlib import closing
from pathlib import Path
import sqlite3


def open_analytics_db(db_path: Path) -> sqlite3.Connection:
    conn = sqlite3.connect(db_path, timeout=30.0)
    conn.execute("PRAGMA journal_mode = WAL;")
    conn.execute("PRAGMA synchronous = NORMAL;")
    conn.execute("PRAGMA busy_timeout = 5000;")
    conn.execute("PRAGMA temp_store = MEMORY;")
    return conn


def ingest_batches(db_path: Path, rows: list[tuple[str, float]]) -> int:
    with closing(open_analytics_db(db_path)) as conn:
        with conn:
            conn.execute("CREATE TABLE IF NOT EXISTS metrics (name TEXT, val REAL)")
            conn.executemany("INSERT INTO metrics (name, val) VALUES (?, ?)", rows)
        return conn.execute("SELECT COUNT(*) FROM metrics").fetchone()[0]
```

## When NOT to Use

* **Do NOT** pull in Pandas or Polars for a 500-row JSON/CSV script; stdlib `csv.DictReader` and `collections.Counter` have zero dependency overhead.
* **Do NOT** use SQLite over a network filesystem (NFS/SMB) in WAL mode—WAL relies on shared-memory locks that break across network mounts.
* **Do NOT** use `synchronous = OFF` for financial or audit data where power loss must not corrupt committed state.

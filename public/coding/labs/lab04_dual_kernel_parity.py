"""Lab 04: Pure-stdlib dual-kernel (reference vs fast-path) parity verification lab."""

from __future__ import annotations

import random


def reference_bm25_tf(tf: int, doc_len: int, avg_dl: float, k1: float = 1.5, b: float = 0.75) -> float:
    """Reference scalar BM25 term-frequency saturation formula."""
    if tf <= 0 or doc_len <= 0 or avg_dl <= 0.0:
        return 0.0
    denom = tf + k1 * (1.0 - b + b * (doc_len / avg_dl))
    return (tf * (k1 + 1.0)) / denom


def fast_batch_bm25_tf(
    pairs: list[tuple[int, int]],
    avg_dl: float,
    k1: float = 1.5,
    b: float = 0.75,
) -> list[float]:
    """Optimized batch kernel with precomputed constants."""
    if avg_dl <= 0.0:
        return [0.0] * len(pairs)
    k1_plus_1 = k1 + 1.0
    base = k1 * (1.0 - b)
    slope = (k1 * b) / avg_dl
    out: list[float] = []
    for tf, dl in pairs:
        if tf <= 0 or dl <= 0:
            out.append(0.0)
        else:
            out.append((tf * k1_plus_1) / (tf + base + slope * dl))
    return out


def main() -> int:
    rng = random.Random(42)
    pairs = [(rng.randint(0, 12), rng.randint(1, 200)) for _ in range(250)]
    avg_dl = 64.5
    fast = fast_batch_bm25_tf(pairs, avg_dl)
    for (tf, dl), f_val in zip(pairs, fast, strict=True):
        ref_val = reference_bm25_tf(tf, dl, avg_dl)
        assert abs(ref_val - f_val) < 1e-12
    print("lab04_dual_kernel_parity: PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

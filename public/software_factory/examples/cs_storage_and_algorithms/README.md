---
type: Reference
title: CS Storage & Algorithms Lab — LSM-Tree, B-Tree, Aho-Corasick, Tarjan SCC, Dijkstra
description: Self-contained Python reference lab implementing classic storage engine primitives and graph/string algorithms.
tags:
- tqr
- coding
- cs-fundamentals
- algorithms
- storage
- examples
status: stable
generated:
  by: agent:antigravity
  at: '2026-11-28T23:42:00Z'
verified:
- by: agent:antigravity
  at: '2026-11-28T23:42:00Z'
stale_after: '2027-05-28'
ccm_layer: L3
tqr_version: '2026.11.28'
---

# CS Storage & Algorithms Lab

Self-contained implementations of foundational storage-engine data structures and graph/string algorithms:

- **Storage (`cs_lab/storage.py`)**:
  - `BloomFilter`: Double-hashing bitset filter (`blake2b` + `sha256`) with zero false negatives.
  - `SSTable`: Immutable sorted string table with sparse key index, tombstone support, and Bloom filter pre-check.
  - `LSMTree`: Write-optimized `MemTable` flushing into immutable `SSTable` levels with compaction.
  - `BTree`: Order-parameterized in-memory B-Tree supporting `put`, `get`, and sorted `range_scan`.
- **Graphs & Strings (`cs_lab/graphs_and_strings.py`)**:
  - `AhoCorasick`: Trie + BFS failure links + dictionary-suffix output links for linear-time multi-pattern matching.
  - `tarjan_scc`: Iterative/recursive Tarjan strongly connected components in $O(V + E)$.
  - `dijkstra`: Min-heap shortest-path solver with path reconstruction for non-negative edge weights.

## Running Tests

```bash
pytest tests/
```

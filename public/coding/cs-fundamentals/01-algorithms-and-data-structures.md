---
type: Reference
title: Algorithms and Data Structures for Systems Engineering
description: Concrete implementations and trade-off analysis for B-Trees vs LSM-Trees, tries, heaps, DSU, range trees, graph algorithms, DP vs greedy, probabilistic sketches, string matching, and Timsort.
tags: [cs, algorithms, data-structures, b-tree, lsm, graphs, sketches, string-matching]
status: stable
generated: { by: "agent:antigravity", at: "2026-11-28T21:00:00Z" }
verified:
  - { by: "human:maintainer", at: "2026-11-28T21:00:00Z" }
stale_after: "2027-05-28"
ccm_layer: L2
tqr_version: "2026.11.28"
---

# 01. Algorithms and Data Structures for Systems Engineering

Choosing the wrong data structure rarely fails unit tests; it fails at 100x scale when random disk seeks saturate IOPS, regex backtracking stalls an ingestion thread, or an exact `set()` exhausts RAM counting unique user IDs.

---

## 1. Storage Engines: B-Trees vs LSM-Trees

A B-Tree updates fixed-size pages (typically 4–16 KiB) in place, causing random 4 KiB writes on NVMe/SSD even when modifying a 32-byte record. An LSM-Tree (Log-Structured Merge-Tree) buffers writes in an in-memory sorted structure (MemTable + WAL) and flushes immutable sorted runs (SSTables) sequentially, trading read amplification and compaction I/O for sequential write throughput.

```python
# Minimal LSM MemTable + SSTable flush model (runnable)
import bisect

class MiniLSM:
    def __init__(self, flush_limit: int = 4) -> None:
        self.memtable: dict[str, bytes] = {}
        self.sstables: list[list[tuple[str, bytes]]] = []
        self.flush_limit = flush_limit

    def put(self, key: str, val: bytes) -> None:
        self.memtable[key] = val
        if len(self.memtable) >= self.flush_limit:
            self.sstables.append(sorted(self.memtable.items()))
            self.memtable.clear()

    def get(self, key: str) -> bytes | None:
        if key in self.memtable:
            return self.memtable[key]
        for run in reversed(self.sstables):  # newest run wins
            idx = bisect.bisect_left(run, (key, b""))
            if idx < len(run) and run[idx][0] == key:
                return run[idx][1]
        return None
```

| Dimension | B+Tree | LSM-Tree |
| :--- | :--- | :--- |
| **Write Pattern** | Random in-place page writes (high write amp on small updates) | Sequential append + background compaction |
| **Point Read** | Predictable $O(\log_B N)$ page hops | Checks MemTable + Bloom filters across $L$ levels |
| **Range Scan** | Fast sequential leaf scan | Merge-iterator across MemTable and active SSTables |
| **Space Amp** | ~1.3x–1.5x (page fragmentation) | ~1.1x (leveled) to 2x+ (size-tiered) |

* **When NOT to Use LSM:** Read-heavy workloads with strict p99 point-read SLAs where compaction jitter or multi-level Bloom misses hurt, or datasets fitting comfortably in RAM.
* **When NOT to Use B-Tree:** High-ingest time-series, telemetry, or append-heavy event logs where random page dirtying saturates SSD endurance.

---

## 2. Tries and Radix Trees

A standard trie allocates one node per character, wasting pointers on sparse keys. A **Radix Tree** (compact prefix tree) compresses single-child chains into edge labels, cutting pointer chasing and cache misses—ideal for HTTP routers, IP CIDR tables, and autocomplete.

```python
class RadixNode:
    def __init__(self) -> None:
        self.edges: dict[str, RadixNode] = {}
        self.route_handler: str | None = None

def insert_route(root: RadixNode, path: str, handler: str) -> None:
    node = root
    while path:
        for edge, child in list(node.edges.items()):
            common = 0
            while common < len(edge) and common < len(path) and edge[common] == path[common]:
                common += 1
            if common == 0:
                continue
            if common < len(edge):
                split = RadixNode()
                split.edges[edge[common:]] = child
                del node.edges[edge]
                node.edges[edge[:common]] = split
                node = split
            else:
                node = child
            path = path[common:]
            break
        else:
            leaf = RadixNode()
            leaf.route_handler = handler
            node.edges[path] = leaf
            return
    node.route_handler = handler
```

* **When NOT to Use:** Exact-match lookups on arbitrary keys (use a flat open-addressed hash table; tries have poor cache locality for random point lookups without prefix queries).

---

## 3. Binary Heaps

A binary min-heap stored in a contiguous array (`parent = (i - 1) >> 1`, `left = 2*i + 1`) gives $O(1)$ peek, $O(\log N)$ push/pop, and $O(N)$ Floyd's heapify without pointer allocations.

* **Systems Use:** Timer wheels / deadline queues (`epoll` timeouts), Dijkstra priority queues, $k$-way SSTable merge.
* **When NOT to Use:** When you need arbitrary-element deletion or decrease-key by value without tracking indices (either use lazy deletion with stale-entry checks or a balanced BST / indexed d-ary heap).

---

## 4. Union-Find (Disjoint Set Union)

Path compression + union by rank/size gives $O(\alpha(N))$ amortized time per operation—practically constant.

```c
#include <stddef.h>

typedef struct {
    int *parent;
    int *size;
} dsu_t;

int dsu_find(dsu_t *dsu, int node_id) {
    int root = node_id;
    while (dsu->parent[root] != root) {
        root = dsu->parent[root];
    }
    while (dsu->parent[node_id] != root) {  // iterative path compression
        int next = dsu->parent[node_id];
        dsu->parent[node_id] = root;
        node_id = next;
    }
    return root;
}

void dsu_union(dsu_t *dsu, int a, int b) {
    int ra = dsu_find(dsu, a), rb = dsu_find(dsu, b);
    if (ra == rb) return;
    if (dsu->size[ra] < dsu->size[rb]) { int tmp = ra; ra = rb; rb = tmp; }
    dsu->parent[rb] = ra;
    dsu->size[ra] += dsu->size[rb];
}
```

* **When NOT to Use:** Dynamic graphs that require edge **deletions** (DSU is monotonic; deletions require Link-Cut Trees or offline divide-and-conquer with rollback DSU).

---

## 5. Segment Trees vs Fenwick Trees (BIT)

Both answer point-update + range-query in $O(\log N)$.

```c
// Fenwick Tree (1-indexed) for prefix sums in 12 lines
void bit_add(long *bit, size_t n, size_t idx, long delta) {
    for (; idx <= n; idx += idx & -idx) bit[idx] += delta;
}

long bit_sum(const long *bit, size_t idx) {
    long acc = 0;
    for (; idx > 0; idx -= idx & -idx) acc += bit[idx];
    return acc;
}
```

| Structure | Memory | Operations Supported |
| :--- | :--- | :--- |
| **Fenwick Tree (BIT)** | $1 \times N$ | Associative **invertible** ops (sum, XOR) |
| **Segment Tree** | $2N$ (iterative) to $4N$ | Any associative monoid (min, max, GCD, matrix mult) + lazy range updates |

* **When NOT to Use:** Static arrays with no updates (use a prefix-sum array for $O(1)$ range sum or Sparse Table for $O(1)$ range min/max).

---

## 6. Graph Algorithms: Dijkstra, A*, Topological Sort, Tarjan SCC

* **Dijkstra ($O((V + E)\log V)$):** Non-negative edge weights only. Fails silently on negative weights (use Bellman-Ford or SPFA).
* **A\* ($f(n) = g(n) + h(n)$):** Optimal if heuristic $h(n)$ is **admissible** (never overestimates) and **consistent** ($h(u) \le w(u,v) + h(v)$).
* **Topological Sort (Kahn's BFS):** Detects cycles (`visited_count < V`) naturally—use for build DAGs, task schedulers, and package dependency resolution.
* **Tarjan's SCC ($O(V + E)$):** Single DFS pass using `disc[u]` and `low[u]` on a stack; collapses cycles into a condensation DAG in reverse topological order.
* **When NOT to Use Dijkstra:** Unweighted graphs (plain BFS is $O(V + E)$ with zero heap overhead).

---

## 7. Dynamic Programming vs Greedy Exchange Argument

Greedy works **only** when you can prove the **exchange property**: swapping any element in an optimal solution with the greedy choice does not worsen the objective (e.g., earliest-deadline-first scheduling, Huffman coding, Kruskal MST). If an exchange can break optimality (e.g., 0/1 Knapsack, arbitrary coin denominations), you need DP over a DAG of overlapping subproblems.

* **When NOT to Use DP:** When state space dimensionality explodes ($>10^7$ states); switch to branch-and-bound, A*, or approximation/LP relaxation.

---

## 8. Probabilistic Sketches: Bloom Filter, HyperLogLog, Count-Min Sketch

| Sketch | Answers | Error Mode | Space |
| :--- | :--- | :--- | :--- |
| **Bloom Filter** | Set membership ($x \in S$) | False positives only ($p \approx (1 - e^{-kn/m})^k$); no deletes without counting | ~9.6 bits/item for 1% FP |
| **HyperLogLog** | Distinct cardinality ($\|S\|$) | $\pm 1.04 / \sqrt{m}$ relative std error | ~1.5 KiB for $10^9$ items at <2% error |
| **Count-Min Sketch** | Point frequency ($\text{count}(x)$) | Overestimates only ($\le \varepsilon N$ with prob $1-\delta$) | $O(\frac{1}{\varepsilon} \ln \frac{1}{\delta})$ counters |

* **When NOT to Use:** When false positives or overestimates are unacceptable (e.g., financial ledger balances, authorization checks) or when $N$ is small enough ($<10^5$) that an exact hash set fits in L3 cache.

---

## 9. String Matching: KMP, Rabin-Karp, Aho-Corasick

* **KMP ($O(N + M)$):** Precomputes longest proper prefix-suffix (`lps`) array so the text pointer never backtracks. Eliminates ReDoS-style $O(N \cdot M)$ worst cases.
* **Rabin-Karp ($O(N + M)$ avg):** Rolling hash over sliding window. Shines when searching for **multiple fixed-length patterns** or 2D/chunked deduplication (Rabin fingerprinting).
* **Aho-Corasick ($O(N + \sum M_i + Z)$):** Trie + failure links. Scans a stream for **thousands of patterns simultaneously** in one linear pass (DLP scanners, WAFs, log routers).
* **When NOT to Use:** Single-pattern short search in C/Python (use `memmem()` / `str.find()`, which leverage Two-Way + SIMD `memchr`).

---

## 10. Timsort

Timsort (Python `list.sort`, Java `Arrays.sort` for objects) exploits **existing order** in real-world data:
1. Scans for natural ascending/descending runs; reverses descending runs.
2. Pads short runs to `minrun` (32–64) via binary insertion sort.
3. Merges runs on a stack maintaining invariants ($A > B + C$ and $B > C$), using **galloping mode** (exponential + binary search) when one run consistently wins.

* **Complexity:** $O(N)$ best case (already sorted), $O(N \log N)$ worst case, stable, $O(N)$ worst-case scratch space.
* **When NOT to Use:** Sorting primitives in tight C loops where stability is unnecessary (use Quicksort/pdqsort/radix sort for $O(1)$ auxiliary memory and better branch/cache behavior).

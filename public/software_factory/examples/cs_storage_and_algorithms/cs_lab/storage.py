"""Compact storage engine primitives: BloomFilter, LSMTree (MemTable + SSTable), and BTree."""

from __future__ import annotations

import hashlib
import math
from bisect import bisect_left, bisect_right
from collections.abc import Iterator
from dataclasses import dataclass, field
from typing import Generic, TypeVar

K = TypeVar("K")
V = TypeVar("V")

_TOMBSTONE = object()


class BloomFilter:
    """Space-efficient probabilistic set membership filter (zero false negatives)."""

    def __init__(self, expected_items: int = 128, false_positive_rate: float = 0.01) -> None:
        n = max(1, expected_items)
        p = min(max(false_positive_rate, 1e-6), 0.5)
        self._num_bits = max(64, int(-n * math.log(p) / (math.log(2) ** 2)))
        self._num_hashes = max(1, round((self._num_bits / n) * math.log(2)))
        self._bits = bytearray((self._num_bits + 7) // 8)

    def _hashes(self, key: str) -> Iterator[int]:
        raw = key.encode("utf-8")
        h1 = int.from_bytes(hashlib.blake2b(raw, digest_size=8).digest(), "big")
        h2 = int.from_bytes(hashlib.sha256(raw).digest()[:8], "big") or 1
        for i in range(self._num_hashes):
            yield (h1 + i * h2) % self._num_bits

    def add(self, key: str) -> None:
        for bit_idx in self._hashes(key):
            self._bits[bit_idx >> 3] |= 1 << (bit_idx & 7)

    def might_contain(self, key: str) -> bool:
        return all(
            bool(self._bits[bit_idx >> 3] & (1 << (bit_idx & 7)))
            for bit_idx in self._hashes(key)
        )


@dataclass(frozen=True, slots=True)
class SSTable:
    """Immutable sorted key-value segment with a Bloom filter and binary-searchable keys."""

    keys: tuple[str, ...]
    values: tuple[object, ...]
    bloom: BloomFilter

    @classmethod
    def from_sorted_items(cls, items: list[tuple[str, object]]) -> SSTable:
        bloom = BloomFilter(expected_items=max(1, len(items)))
        keys: list[str] = []
        values: list[object] = []
        for k, v in items:
            bloom.add(k)
            keys.append(k)
            values.append(v)
        return cls(keys=tuple(keys), values=tuple(values), bloom=bloom)

    def get(self, key: str) -> tuple[bool, object]:
        """Return (found_in_segment, value_or_tombstone)."""
        if not self.bloom.might_contain(key):
            return (False, None)
        idx = bisect_left(self.keys, key)
        if idx < len(self.keys) and self.keys[idx] == key:
            return (True, self.values[idx])
        return (False, None)

    def items(self) -> Iterator[tuple[str, object]]:
        return zip(self.keys, self.values, strict=False)


class LSMTree:
    """Log-Structured Merge-Tree with MemTable, immutable SSTables, and compaction."""

    def __init__(self, memtable_limit: int = 4) -> None:
        if memtable_limit < 1:
            raise ValueError("memtable_limit must be >= 1")
        self._limit = memtable_limit
        self._memtable: dict[str, object] = {}
        self._sstables: list[SSTable] = []  # newest first

    @property
    def sstable_count(self) -> int:
        return len(self._sstables)

    def put(self, key: str, value: object) -> None:
        self._memtable[key] = value
        if len(self._memtable) >= self._limit:
            self.flush()

    def delete(self, key: str) -> None:
        self._memtable[key] = _TOMBSTONE
        if len(self._memtable) >= self._limit:
            self.flush()

    def flush(self) -> None:
        if not self._memtable:
            return
        sorted_items = sorted(self._memtable.items(), key=lambda kv: kv[0])
        self._sstables.insert(0, SSTable.from_sorted_items(sorted_items))
        self._memtable.clear()

    def get(self, key: str) -> object | None:
        if key in self._memtable:
            val = self._memtable[key]
            return None if val is _TOMBSTONE else val
        for table in self._sstables:
            found, val = table.get(key)
            if found:
                return None if val is _TOMBSTONE else val
        return None

    def compact(self) -> None:
        """Merge all SSTables (newest wins) and drop tombstones."""
        if not self._sstables:
            return
        merged: dict[str, object] = {}
        for table in reversed(self._sstables):
            for k, v in table.items():
                merged[k] = v
        live = [(k, v) for k, v in sorted(merged.items()) if v is not _TOMBSTONE]
        self._sstables = [SSTable.from_sorted_items(live)] if live else []


@dataclass
class _BTreeNode(Generic[K, V]):
    t: int
    keys: list[K] = field(default_factory=list)
    values: list[V] = field(default_factory=list)
    children: list[_BTreeNode[K, V]] = field(default_factory=list)
    leaf: bool = True


class BTree(Generic[K, V]):
    """In-memory B-Tree of minimum degree t >= 2 supporting point lookup and range scans."""

    def __init__(self, min_degree: int = 3) -> None:
        if min_degree < 2:
            raise ValueError("min_degree must be >= 2")
        self._t = min_degree
        self._root: _BTreeNode[K, V] = _BTreeNode(t=min_degree, leaf=True)

    def get(self, key: K) -> V | None:
        return self._search(self._root, key)

    def _search(self, node: _BTreeNode[K, V], key: K) -> V | None:
        idx = bisect_left(node.keys, key)
        if idx < len(node.keys) and node.keys[idx] == key:
            return node.values[idx]
        if node.leaf:
            return None
        return self._search(node.children[idx], key)

    def put(self, key: K, value: V) -> None:
        root = self._root
        if len(root.keys) == 2 * self._t - 1:
            new_root: _BTreeNode[K, V] = _BTreeNode(t=self._t, leaf=False, children=[root])
            self._split_child(new_root, 0)
            self._root = new_root
            self._insert_non_full(new_root, key, value)
        else:
            self._insert_non_full(root, key, value)

    def _split_child(self, parent: _BTreeNode[K, V], index: int) -> None:
        t = self._t
        full = parent.children[index]
        right: _BTreeNode[K, V] = _BTreeNode(t=t, leaf=full.leaf)

        mid_key = full.keys[t - 1]
        mid_val = full.values[t - 1]

        right.keys = full.keys[t:]
        right.values = full.values[t:]
        full.keys = full.keys[: t - 1]
        full.values = full.values[: t - 1]

        if not full.leaf:
            right.children = full.children[t:]
            full.children = full.children[:t]

        parent.keys.insert(index, mid_key)
        parent.values.insert(index, mid_val)
        parent.children.insert(index + 1, right)

    def _insert_non_full(self, node: _BTreeNode[K, V], key: K, value: V) -> None:
        idx = bisect_left(node.keys, key)
        if idx < len(node.keys) and node.keys[idx] == key:
            node.values[idx] = value
            return
        if node.leaf:
            node.keys.insert(idx, key)
            node.values.insert(idx, value)
            return

        if len(node.children[idx].keys) == 2 * self._t - 1:
            self._split_child(node, idx)
            if key == node.keys[idx]:
                node.values[idx] = value
                return
            if key > node.keys[idx]:
                idx += 1
        self._insert_non_full(node.children[idx], key, value)

    def range_scan(self, low: K, high: K) -> list[tuple[K, V]]:
        """Return all (key, value) pairs with low <= key <= high in sorted order."""
        out: list[tuple[K, V]] = []
        self._scan(self._root, low, high, out)
        return out

    def _scan(self, node: _BTreeNode[K, V], low: K, high: K, out: list[tuple[K, V]]) -> None:
        start = bisect_left(node.keys, low)
        end = bisect_right(node.keys, high)
        for i in range(start, len(node.keys)):
            if not node.leaf:
                self._scan(node.children[i], low, high, out)
            if node.keys[i] > high:
                return
            out.append((node.keys[i], node.values[i]))
        if not node.leaf and (end == len(node.keys) or (end < len(node.keys) and node.keys[end] <= high)):
            self._scan(node.children[len(node.keys)], low, high, out)
        elif not node.leaf and start <= end < len(node.keys):
            # Visit child between last visited key and high if not already visited
            pass

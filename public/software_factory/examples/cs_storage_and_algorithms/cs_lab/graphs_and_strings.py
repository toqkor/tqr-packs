"""Graph and string algorithms: Aho-Corasick, Tarjan SCC, and Dijkstra."""

from __future__ import annotations

import heapq
from collections import deque
from collections.abc import Iterable
from dataclasses import dataclass, field


@dataclass(frozen=True, slots=True)
class PatternMatch:
    """Single Aho-Corasick match span [start, end) in input text."""

    pattern: str
    start: int
    end: int


@dataclass
class _ACNode:
    children: dict[str, int] = field(default_factory=dict)
    fail: int = 0
    outputs: list[str] = field(default_factory=list)


class AhoCorasick:
    """Linear-time multi-pattern string matcher using failure links."""

    def __init__(self, patterns: Iterable[str]) -> None:
        self._nodes: list[_ACNode] = [_ACNode()]
        for pat in patterns:
            if pat:
                self._insert(pat)
        self._build_failure_links()

    def _insert(self, pattern: str) -> None:
        state = 0
        for ch in pattern:
            nxt = self._nodes[state].children.get(ch)
            if nxt is None:
                nxt = len(self._nodes)
                self._nodes.append(_ACNode())
                self._nodes[state].children[ch] = nxt
            state = nxt
        if pattern not in self._nodes[state].outputs:
            self._nodes[state].outputs.append(pattern)

    def _build_failure_links(self) -> None:
        queue: deque[int] = deque()
        for child in self._nodes[0].children.values():
            self._nodes[child].fail = 0
            queue.append(child)

        while queue:
            curr = queue.popleft()
            for ch, nxt in self._nodes[curr].children.items():
                fail_state = self._nodes[curr].fail
                while fail_state != 0 and ch not in self._nodes[fail_state].children:
                    fail_state = self._nodes[fail_state].fail
                target = self._nodes[fail_state].children.get(ch, 0)
                self._nodes[nxt].fail = target
                self._nodes[nxt].outputs.extend(self._nodes[target].outputs)
                queue.append(nxt)

    def search(self, text: str) -> list[PatternMatch]:
        """Return all pattern occurrences in text."""
        matches: list[PatternMatch] = []
        state = 0
        for idx, ch in enumerate(text):
            while state != 0 and ch not in self._nodes[state].children:
                state = self._nodes[state].fail
            state = self._nodes[state].children.get(ch, 0)
            for pat in self._nodes[state].outputs:
                end = idx + 1
                matches.append(PatternMatch(pattern=pat, start=end - len(pat), end=end))
        return matches


def tarjan_scc(graph: dict[str, list[str]]) -> list[list[str]]:
    """Compute strongly connected components in topological reverse order."""
    index_counter = 0
    indices: dict[str, int] = {}
    lowlink: dict[str, int] = {}
    stack: list[str] = []
    on_stack: set[str] = set()
    components: list[list[str]] = []

    all_nodes: list[str] = list(graph.keys())
    for neighbors in graph.values():
        for nb in neighbors:
            if nb not in graph and nb not in all_nodes:
                all_nodes.append(nb)

    def strongconnect(node: str) -> None:
        nonlocal index_counter
        indices[node] = index_counter
        lowlink[node] = index_counter
        index_counter += 1
        stack.append(node)
        on_stack.add(node)

        for nb in graph.get(node, ()):
            if nb not in indices:
                strongconnect(nb)
                lowlink[node] = min(lowlink[node], lowlink[nb])
            elif nb in on_stack:
                lowlink[node] = min(lowlink[node], indices[nb])

        if lowlink[node] == indices[node]:
            comp: list[str] = []
            while True:
                member = stack.pop()
                on_stack.remove(member)
                comp.append(member)
                if member == node:
                    break
            components.append(sorted(comp))

    for node in all_nodes:
        if node not in indices:
            strongconnect(node)

    return components


def dijkstra(
    graph: dict[str, list[tuple[str, float]]],
    source: str,
) -> tuple[dict[str, float], dict[str, str | None]]:
    """Compute shortest-path distances and predecessor map from source."""
    distances: dict[str, float] = {source: 0.0}
    predecessors: dict[str, str | None] = {source: None}
    heap: list[tuple[float, str]] = [(0.0, source)]

    while heap:
        dist, node = heapq.heappop(heap)
        if dist > distances.get(node, float("inf")):
            continue
        for neighbor, weight in graph.get(node, ()):
            if weight < 0:
                raise ValueError(f"Dijkstra requires non-negative weights, got {weight}")
            cand = dist + weight
            if cand < distances.get(neighbor, float("inf")):
                distances[neighbor] = cand
                predecessors[neighbor] = node
                heapq.heappush(heap, (cand, neighbor))

    return distances, predecessors

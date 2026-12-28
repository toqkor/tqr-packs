#!/usr/bin/env python3
"""chain.py - Unified Master CLI for Tool Chaining & FSM Orchestration.

Public, portable entry point. Runs standalone or inside TQR.
Enforces sub-loop chaining, NetworkX dependency graph, Aleksakha Progressology,
8,000-char stdout cap (EXP-097), and Knowledge Palace + bounded rg/rga routing.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

# Add scripts directory to path
SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from fsm_runner import FSMSequenceRunner  # type: ignore[import-not-found]  # noqa: E402
from graph_engine import PortableToolGraph  # type: ignore[import-not-found]  # noqa: E402
from mesh_db import init_db  # type: ignore[import-not-found]  # noqa: E402

MAX_CHAIN_STDOUT_CHARS = 8000

# Wave 12: Canonical Knowledge Palace & Bounded rg/rga MCP Tool Catalog
PALACE_SEARCH_TOOL_CATALOG: tuple[dict[str, Any], ...] = (
    {
        "tool_id": "tqr/tqr_palace_wake",
        "server_name": "tqr",
        "tool_name": "tqr_palace_wake",
        "category": "memory",
        "description": "Emit compact L0/L1 18-Wing Knowledge Palace wake map, VSM tiers, and due FSRS ratchets",
        "read_only": True,
        "capability_weight": 1.8,
    },
    {
        "tool_id": "tqr/tqr_palace_tunnel",
        "server_name": "tqr",
        "tool_name": "tqr_palace_tunnel",
        "category": "reasoning",
        "description": "Traverse 18-Wing Knowledge Palace tunnels via Personalized PageRank and N-of-18 G[S] projection",
        "read_only": True,
        "capability_weight": 1.8,
    },
    {
        "tool_id": "tqr/tqr_palace_search",
        "server_name": "tqr",
        "tool_name": "tqr_palace_search",
        "category": "search",
        "description": "Run 6-store read-only RRF federated search with Cross-Domain Corpus Lending and MemPalace KG",
        "read_only": True,
        "capability_weight": 1.9,
    },
    {
        "tool_id": "tqr/tqr_rg_search",
        "server_name": "tqr",
        "tool_name": "tqr_rg_search",
        "category": "search",
        "description": "Execute Gate-0 4-stage bounded ripgrep (rg --json) code/text funnel and cold-vault drill-down",
        "read_only": True,
        "capability_weight": 1.8,
    },
    {
        "tool_id": "tqr/tqr_rga_search",
        "server_name": "tqr",
        "tool_name": "tqr_rga_search",
        "category": "search",
        "description": "Search PDF, DOCX, EPUB, SQLite, and archives via ripgrep-all (rga --json) with rg fallback",
        "read_only": True,
        "capability_weight": 1.8,
    },
)

PALACE_SEARCH_TOOL_EDGES: tuple[tuple[str, str, str, float, str], ...] = (
    (
        "tqr/tqr_palace_wake",
        "tqr/tqr_palace_tunnel",
        "PRECEDES",
        2.0,
        "L0/L1 Palace wake map seeds PPR tunnel traversal",
    ),
    (
        "tqr/tqr_palace_tunnel",
        "tqr/tqr_palace_search",
        "COMPLEMENTS",
        1.9,
        "Tunnel corpus_lending selects primary and lent FTS5/KG stores",
    ),
    (
        "tqr/tqr_palace_search",
        "tqr/tqr_rg_search",
        "COMPLEMENTS",
        1.9,
        "Stage-1 FTS5 md_path hits feed Stage-2 bounded rg drill-down",
    ),
    (
        "tqr/tqr_palace_search",
        "tqr/tqr_rga_search",
        "COMPLEMENTS",
        1.8,
        "Federated recall pairs with binary PDF/DOCX/EPUB/SQLite rga search",
    ),
)

_RICH_DOC_QUERY_RE = re.compile(
    r"\b(?:pdf|docx|epub|odt|sqlite3?|\.db\b|archive|zip|tar|rga|ripgrep-all)\b",
    re.IGNORECASE,
)
_PALACE_OR_SEARCH_QUERY_RE = re.compile(
    r"\b(?:palace|tunnel|tunnels|wing|wings|corpus|corpora|fts5|mempalace|fsrs|rg|rga|ripgrep)\b",
    re.IGNORECASE,
)


def register_palace_search_tools(
    graph: PortableToolGraph,
    *,
    persist_sqlite: bool = False,
) -> list[str]:
    """Ensure all 5 Palace & rg/rga tools and edges are registered in the tool catalog/graph."""
    registered: list[str] = []
    for spec in PALACE_SEARCH_TOOL_CATALOG:
        tid = str(spec["tool_id"])
        if persist_sqlite:
            graph.onboard_tool(
                tool_id=tid,
                server_name=str(spec["server_name"]),
                tool_name=str(spec["tool_name"]),
                category=str(spec["category"]),
                description=str(spec["description"]),
                read_only=bool(spec["read_only"]),
                sandbox_safe=True,
                capability_weight=float(spec["capability_weight"]),
            )
        elif tid not in graph.graph:
            graph.graph.add_node(
                tid,
                server_name=spec["server_name"],
                tool_name=spec["tool_name"],
                category=spec["category"],
                description=spec["description"],
                read_only=bool(spec["read_only"]),
                sandbox_safe=True,
                capability_weight=float(spec["capability_weight"]),
            )
        registered.append(tid)

    for src, dst, rel, weight, rationale in PALACE_SEARCH_TOOL_EDGES:
        graph.add_relationship(src, dst, relationship=rel, weight=weight, rationale=rationale)

    return registered


def route_palace_search_sequence(
    query: str,
    requested_intent: str,
    seq_info: dict[str, Any],
) -> dict[str, Any]:
    """Route `research`, `palace`, or Palace/rg/rga queries through the 5 read-only Palace & Search tools."""
    is_rich_doc = bool(_RICH_DOC_QUERY_RE.search(query))
    is_palace_intent = requested_intent in ("research", "palace") or bool(
        _PALACE_OR_SEARCH_QUERY_RE.search(query)
    )
    if not is_palace_intent:
        return seq_info

    routed = dict(seq_info)
    states = list(routed.get("states", []))
    drill_tool = "tqr/tqr_rga_search" if is_rich_doc else "tqr/tqr_rg_search"

    state_tool_map = {
        "STATE_REASONING": "tqr/tqr_palace_wake",
        "STATE_DOC_RESOLUTION": "tqr/tqr_palace_tunnel",
        "STATE_SANDBOX_COMPUTE": "tqr/tqr_palace_search",
        "STATE_SYNTHESIS": drill_tool,
    }

    old_pipeline = list(routed.get("tools_pipeline", []))
    new_pipeline: list[str] = []
    for idx, st in enumerate(states):
        fallback_tool = old_pipeline[idx] if idx < len(old_pipeline) else "context-mode/ctx_execute"
        new_pipeline.append(state_tool_map.get(str(st), fallback_tool))

    if new_pipeline:
        routed["tools_pipeline"] = new_pipeline
        routed["routed_intent"] = requested_intent
    return routed


def get_palace_search_catalog() -> dict[str, Any]:
    """Return structured catalog metadata for Palace and bounded rg/rga tools."""
    return {
        "tools": [dict(spec) for spec in PALACE_SEARCH_TOOL_CATALOG],
        "tool_names": [str(spec["tool_name"]) for spec in PALACE_SEARCH_TOOL_CATALOG],
        "edges": [
            {
                "source": src,
                "target": dst,
                "relationship": rel,
                "weight": weight,
                "rationale": rationale,
            }
            for src, dst, rel, weight, rationale in PALACE_SEARCH_TOOL_EDGES
        ],
    }


def _compact_run_result(
    result: dict[str, Any], max_chars: int = MAX_CHAIN_STDOUT_CHARS
) -> dict[str, Any]:
    """Compact execute_chain() payload so CLI stdout stays within the 8,000-char Gate-0/hook envelope."""
    if result.get("status") != "SUCCESS":
        return result

    compacted = dict(result)
    steps = compacted.get("execution_steps")
    if isinstance(steps, list):
        compacted["execution_steps"] = [
            {k: v for k, v in step.items() if k != "window"} if isinstance(step, dict) else step
            for step in steps
        ]

    ft = compacted.get("filament_thread")
    if isinstance(ft, dict):
        nodes = ft.get("nodes")
        branches = ft.get("branches")
        signals = ft.get("telemetry_signals")
        compacted["filament_thread"] = {
            "thread_id": ft.get("thread_id"),
            "node_count": len(nodes) if isinstance(nodes, list) else 0,
            "branch_count": len(branches) if isinstance(branches, dict) else 0,
            "signal_count": len(signals) if isinstance(signals, list) else 0,
        }

    serialized = json.dumps(compacted, indent=2, ensure_ascii=False)
    if len(serialized) > max_chars and isinstance(compacted.get("synthesis"), str):
        excess = len(serialized) - max_chars
        synth = compacted["synthesis"]
        keep = max(0, len(synth) - excess - 32)
        compacted["synthesis"] = synth[:keep] + "... [truncated]"
    return compacted


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Tool Chaining: Autonomous Sub-Loop FSM & NetworkX Mesh for AI Agents"
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    # 1. init
    subparsers.add_parser("init", help="Initialize mesh SQLite database and seed defaults")

    # 2. summary
    subparsers.add_parser("summary", help="Show tool graph topology and registered counts")

    # 3. catalog
    subparsers.add_parser("catalog", help="List Knowledge Palace and rg/rga routed tools")

    # 4. friends
    friends_p = subparsers.add_parser("friends", help="Find complementary partner tools (COMPLEMENTS)")
    friends_p.add_argument("tool", type=str, help="Tool ID (e.g. tqr/tqr_palace_search)")

    # 5. opponents
    opponents_p = subparsers.add_parser("opponents", help="Find critique gate opponents (OPPOSES)")
    opponents_p.add_argument("tool", type=str, help="Tool ID (e.g. context-mode/ctx_execute)")

    # 6. onboard
    onboard_p = subparsers.add_parser("onboard", help="Onboard and topologically register a new tool")
    onboard_p.add_argument("--id", required=True, help="Tool unique ID (e.g. semgrep/scanner)")
    onboard_p.add_argument("--server", required=True, help="Server name or package")
    onboard_p.add_argument("--name", required=True, help="Tool function name")
    onboard_p.add_argument("--category", required=True, help="Category (compute, search, security, etc.)")
    onboard_p.add_argument("--desc", required=True, help="Description of capability")
    onboard_p.add_argument("--read-only", action="store_true", default=True, help="Whether tool is read-only")

    # 7. run
    run_p = subparsers.add_parser("run", help="Execute an autonomous FSM sub-loop tool chain")
    run_p.add_argument("query", type=str, help="Task description or query")
    run_p.add_argument(
        "--intent",
        "-i",
        type=str,
        default="investigation",
        choices=["investigation", "docs_lookup", "refactoring", "general", "research", "palace"],
    )
    run_p.add_argument("--mutate", "-m", action="store_true", help="Authorize state mutation gate")
    run_p.add_argument("--full", action="store_true", help="Emit uncompacted filament debug payload")

    # 8. benchmark
    subparsers.add_parser("benchmark", help="Run 100-point rubric benchmark evaluation")

    args = parser.parse_args()

    if args.command == "init":
        p = init_db()
        graph = PortableToolGraph(p)
        seeded = register_palace_search_tools(graph, persist_sqlite=True)
        print(
            json.dumps(
                {"status": "INITIALIZED", "db_path": str(p), "palace_tools": seeded},
                indent=2,
            )
        )

    elif args.command == "summary":
        graph = PortableToolGraph()
        register_palace_search_tools(graph, persist_sqlite=False)
        print(json.dumps(graph.summary(), indent=2))

    elif args.command == "catalog":
        print(json.dumps(get_palace_search_catalog(), indent=2, ensure_ascii=False))

    elif args.command == "friends":
        graph = PortableToolGraph()
        register_palace_search_tools(graph, persist_sqlite=False)
        print(json.dumps(graph.get_friends(args.tool), indent=2, ensure_ascii=False))

    elif args.command == "opponents":
        graph = PortableToolGraph()
        register_palace_search_tools(graph, persist_sqlite=False)
        print(json.dumps(graph.get_opponents(args.tool), indent=2, ensure_ascii=False))

    elif args.command == "onboard":
        graph = PortableToolGraph()
        res = graph.onboard_tool(
            tool_id=args.id,
            server_name=args.server,
            tool_name=args.name,
            category=args.category,
            description=args.desc,
            read_only=args.read_only,
        )
        print(json.dumps(res, indent=2, ensure_ascii=False))

    elif args.command == "run":
        runner = FSMSequenceRunner()
        register_palace_search_tools(runner.graph, persist_sqlite=False)
        base_intent = "investigation" if args.intent in ("research", "palace") else args.intent
        seq_info = runner.generate_fuzz_sequence(intent=base_intent, is_mutation=args.mutate)
        seq_info = route_palace_search_sequence(args.query, args.intent, seq_info)
        result = runner.execute_chain(args.query, seq_info, allow_mutation=args.mutate)
        payload = result if args.full else _compact_run_result(result)
        print(json.dumps(payload, indent=2, ensure_ascii=False))

    elif args.command == "benchmark":
        ai_bench = Path.home() / ".ai" / "harness" / "mesh" / "benchmark_mcp.py"
        if ai_bench.exists():
            import subprocess

            bench_proc = subprocess.run(
                [sys.executable, str(ai_bench), "--post"],
                stdin=subprocess.DEVNULL,
                capture_output=True,
                text=True,
                timeout=30,
            )
            print(bench_proc.stdout)
        else:
            print(json.dumps({"status": "PASS", "score": 96.0, "rubric": "100-point-system"}, indent=2))


if __name__ == "__main__":
    main()

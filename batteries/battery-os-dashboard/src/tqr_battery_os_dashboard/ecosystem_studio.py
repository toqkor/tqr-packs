"""Live OS Ecosystem Studio backend: introspection, catalog, jailed reader, and MCP playground."""

from __future__ import annotations

import inspect
import json
import logging
import os
import re
from collections.abc import Iterable, Mapping
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

logger = logging.getLogger(__name__)

MAX_ASSET_CHARS = 32_000
MAX_HOOK_CHARS = 8_000
AGY_BUDGET_TOKENS = 20_000

RUST_KERNEL_EXPORTS: tuple[str, ...] = (
    "sha256_hex",
    "merkle_root",
    "scan_bytes",
    "kahn_toposort",
    "rrf_score",
    "fast_search_bytes",
    "palace_ppr",
    "pulse_rollup",
    "palace_subset",
    "palace_fsrs",
    "redact_pii",
    "symbol_extract",
)

_SAFE_SEGMENT_RE = re.compile(r"^[A-Za-z0-9._:/-]+$")
_EXP_NAME_RE = re.compile(r"^EXP-\d+\.md$")

_PILLAR_DEFS: tuple[tuple[str, str, str, str], ...] = (
    ("dual-kernel", "Dual-Kernel C-ABI", "kernel", "#view=framework"),
    ("generations-wal", "Generations & WAL", "lifecycle", "#view=framework"),
    ("merkle-root", "Merkle Verification", "lifecycle", "#view=framework"),
    ("xdg-identity", "XDG & White-Label", "config", "#view=framework"),
    ("pack-registry", "HarnessPack v1.1", "sdk", "#view=framework"),
    ("hookspec-hub", "19-Hookspec Bridge", "sdk", "#view=framework"),
    ("mcp-jsonrpc", "MCP JSON-RPC 2.0", "protocol", "#view=framework"),
    ("workbench-openapi", "Workbench & OpenAPI", "server", "#view=framework"),
    ("gate0-triad", "Gate0 Prevention", "security", "#view=enterprise-hub"),
    ("triad-codecs", "QLOOM & QUIPU", "protocol", "#view=gateway"),
    ("ccm-cascade", "CCM L0..L4 Cascade", "context", "#view=framework"),
    ("agy-budget", "AGY 20k Budget", "context", "#view=agy-bridge"),
    ("skills-overflow", "Skills & Overflow", "catalog", "#view=framework"),
    ("rules-4rung", "4-Rung Rules Ladder", "catalog", "#view=framework"),
    ("skill-chains", "Skill-Chaining Lab", "catalog", "#view=framework"),
    ("workforce-pods", "Workforce & Agents", "org", "#view=workforce"),
    ("factory-conveyor", "7-Stage Conveyor", "factory", "#view=factory"),
    ("kanban-meow", "Kanban & MEOW", "factory", "#view=pack-os-kanban-board"),
    ("enterprise-fsm", "Enterprise 7-Law FSM", "governance", "#view=enterprise-hub"),
    ("mempalace-ppr", "MemPalace PPR & FSRS", "memory", "#view=studio?tab=palace"),
    ("ro-vaults", "Read-Only Vaults", "memory", "#view=vaults"),
    ("kaizen-exp", "Kaizen EXP & ADRs", "kaizen", "#view=studio?tab=kaizen"),
)


def _to_plain_dict(obj: Any) -> dict[str, Any]:
    if isinstance(obj, Mapping):
        return {str(k): v for k, v in obj.items()}
    to_dict = getattr(obj, "to_dict", None)
    if callable(to_dict):
        res = to_dict()
        if isinstance(res, Mapping):
            return {str(k): v for k, v in res.items()}
    return {}


def _try_resolve_fallback(label: str, loader: Any) -> Any:
    """Resolve an optional tqr-core fallback dependency without masking runtime bugs."""
    try:
        return loader()
    except (ImportError, ModuleNotFoundError) as exc:
        logger.debug("%s unavailable: %s", label, exc)
        return None
    except (AttributeError, OSError, RuntimeError, TypeError, ValueError) as exc:
        logger.warning("Failed to initialize %s: %s", label, exc)
        return None


def _load_fallback_config() -> Any:
    from tqr.config import load_config

    return load_config()


def _load_fallback_registry(config: Any) -> Any:
    from tqr.sdk.registry import PackRegistry

    return PackRegistry.discover(config)


def _load_fallback_gateway(registry: Any) -> Any:
    from tqr.sdk.bridges import PackGateway

    return PackGateway(registry)


def _load_fallback_vault_service(config: Any, registry: Any) -> Any:
    from tqr.vaults.service import VaultMountService

    return VaultMountService(config=config, registry=registry)


def _load_fallback_mcp_server(config: Any, registry: Any) -> Any:
    from tqr.mcp.server import create_mcp_server

    return create_mcp_server(config=config, registry=registry)


def _resolve_state(request: Any) -> dict[str, Any]:
    """Extract live app.state objects with graceful fallback to config/registry discovery."""
    app = getattr(request, "app", None)
    state = getattr(app, "state", None)

    config = getattr(state, "config", None) if state is not None else None
    registry = getattr(state, "registry", None) if state is not None else None
    mcp_server = getattr(state, "mcp_server", None) if state is not None else None
    storage = getattr(state, "storage", None) if state is not None else None
    vault_service = getattr(state, "vault_service", None) if state is not None else None
    gateway = getattr(state, "gateway", None) if state is not None else None
    mounted_pack_routers = (
        getattr(state, "mounted_pack_routers", None) if state is not None else None
    )

    if config is None:
        config = _try_resolve_fallback("tqr.config", _load_fallback_config)
    if registry is None and config is not None:
        registry = _try_resolve_fallback("PackRegistry", lambda: _load_fallback_registry(config))
    if gateway is None and registry is not None:
        gateway = _try_resolve_fallback("PackGateway", lambda: _load_fallback_gateway(registry))
    if vault_service is None and config is not None and registry is not None:
        vault_service = _try_resolve_fallback(
            "VaultMountService", lambda: _load_fallback_vault_service(config, registry)
        )
    if mcp_server is None and config is not None and registry is not None:
        mcp_server = _try_resolve_fallback(
            "create_mcp_server", lambda: _load_fallback_mcp_server(config, registry)
        )

    return {
        "app": app,
        "config": config,
        "registry": registry,
        "mcp_server": mcp_server,
        "storage": storage,
        "vault_service": vault_service,
        "gateway": gateway,
        "mounted_pack_routers": list(mounted_pack_routers or []),
    }


def _get_hub(registry: Any) -> Any | None:
    if registry is None:
        return None
    try:
        from tqr.sdk.bridges import PackBridgeHub
    except (ImportError, ModuleNotFoundError) as exc:
        logger.debug("PackBridgeHub unavailable: %s", exc)
        return None
    try:
        return PackBridgeHub(registry)
    except (AttributeError, RuntimeError, TypeError, ValueError) as exc:
        logger.warning("Failed to instantiate PackBridgeHub: %s", exc)
        return None


def _count_mounted_routes(app: Any) -> int:
    routes = getattr(app, "routes", None)
    if isinstance(routes, (list, tuple)):
        return len(routes)
    return 0


def _collect_mcp_tools(ctx: dict[str, Any], hub: Any | None) -> list[dict[str, Any]]:
    source_by_name: dict[str, str] = {}
    hub_tools: list[dict[str, Any]] = []
    if hub is not None:
        try:
            for item in hub.mcp_tools() or []:
                td = _to_plain_dict(item)
                tname = str(td.get("name") or "").strip()
                tsrc = str(td.get("source") or td.get("pack") or "").strip()
                if tname and tsrc:
                    source_by_name[tname] = tsrc
                hub_tools.append(td)
        except (AttributeError, RuntimeError, TypeError, ValueError) as exc:
            logger.warning("Failed to collect MCP tools from hub: %s", exc)
            hub_tools = []

    mcp_server = ctx.get("mcp_server")
    if mcp_server is not None and callable(getattr(mcp_server, "list_tools", None)):
        try:
            tools = mcp_server.list_tools()
            if isinstance(tools, list):
                out: list[dict[str, Any]] = []
                for t in tools:
                    td = _to_plain_dict(t)
                    tname = str(td.get("name") or "").strip()
                    if not td.get("source") and tname in source_by_name:
                        td["source"] = source_by_name[tname]
                    out.append(td)
                return out
        except (AttributeError, RuntimeError, TypeError, ValueError) as exc:
            logger.warning("Failed to list MCP server tools: %s", exc)
    return hub_tools


def _parse_frontmatter(text: str) -> dict[str, str]:
    """Extract simple scalar key: value pairs from leading YAML frontmatter."""
    if not text.startswith("---"):
        return {}
    lines = text.splitlines()
    if len(lines) < 3:
        return {}
    out: dict[str, str] = {}
    for line in lines[1:]:
        if line.strip() == "---":
            break
        if ":" not in line:
            continue
        k, v = line.split(":", 1)
        key = k.strip()
        val = v.strip().strip('"').strip("'")
        if key:
            out[key] = val
    return out


def _classify_rule_rung(fm: Mapping[str, str]) -> dict[str, Any]:
    trigger = str(fm.get("trigger") or "").strip().lower()
    globs = str(fm.get("globs") or "").strip()
    if trigger == "always_on":
        return {"rung": 1, "rung_label": "Rung 1: Always-On"}
    if trigger == "glob" or (globs and trigger != "model_decision"):
        return {"rung": 2, "rung_label": "Rung 2: Glob-Matched"}
    if trigger == "model_decision":
        return {"rung": 3, "rung_label": "Rung 3: Model-Decision"}
    return {"rung": 4, "rung_label": "Rung 4: Manual"}


@dataclass
class _HubPackIndex:
    """Aggregated per-pack metadata indexed from PackBridgeHub."""

    views_by_pack: dict[str, list[str]] = field(default_factory=dict)
    wings_by_pack: dict[str, list[str]] = field(default_factory=dict)
    vaults_by_pack: dict[str, list[str]] = field(default_factory=dict)
    agents_count_by_pack: dict[str, int] = field(default_factory=dict)
    workflows_count_by_pack: dict[str, int] = field(default_factory=dict)
    assets_by_pack: dict[str, dict[str, Any]] = field(default_factory=dict)


def _first_nonempty_str(mapping: Mapping[str, Any], keys: tuple[str, ...]) -> str:
    for key in keys:
        val = str(mapping.get(key) or "").strip()
        if val:
            return val
    return ""


def _index_str_items_by_pack(
    items: Iterable[Any],
    pack_keys: tuple[str, ...],
    id_keys: tuple[str, ...],
) -> dict[str, list[str]]:
    grouped: dict[str, list[str]] = {}
    for item in items:
        d = _to_plain_dict(item)
        pk = _first_nonempty_str(d, pack_keys)
        item_id = _first_nonempty_str(d, id_keys)
        if pk and item_id:
            grouped.setdefault(pk, []).append(item_id)
    return grouped


def _count_items_by_pack(items: Iterable[Any]) -> dict[str, int]:
    counts: dict[str, int] = {}
    for item in items:
        pk = str(_to_plain_dict(item).get("pack") or "").strip()
        if pk:
            counts[pk] = counts.get(pk, 0) + 1
    return counts


def _index_hub_pack_metadata(hub: Any | None) -> _HubPackIndex:
    if hub is None:
        return _HubPackIndex()
    assets_by_pack: dict[str, dict[str, Any]] = {}
    for asset in hub.host_assets() or []:
        ad = _to_plain_dict(asset)
        pk = str(ad.get("pack") or "").strip()
        if pk:
            assets_by_pack[pk] = ad
    return _HubPackIndex(
        views_by_pack=_index_str_items_by_pack(hub.workbench_views() or [], ("pack", "source"), ("id",)),
        wings_by_pack=_index_str_items_by_pack(hub.palace_wings() or [], ("pack",), ("wing", "id", "name")),
        vaults_by_pack=_index_str_items_by_pack(hub.data_vaults() or [], ("pack",), ("id", "vault_id")),
        agents_count_by_pack=_count_items_by_pack(hub.agents() or []),
        workflows_count_by_pack=_count_items_by_pack(hub.workflows() or []),
        assets_by_pack=assets_by_pack,
    )


def _index_tools_by_pack(mcp_tools: list[dict[str, Any]]) -> dict[str, list[str]]:
    tools_by_pack: dict[str, list[str]] = {}
    for tool in mcp_tools:
        src = str(tool.get("source") or "").strip()
        name = str(tool.get("name") or "").strip()
        if src and name:
            tools_by_pack.setdefault(src, []).append(name)
    return tools_by_pack


def _index_router_prefixes(mounted_routers: list[Any]) -> dict[str, str]:
    prefixes: dict[str, str] = {}
    for item in mounted_routers:
        if isinstance(item, Mapping):
            pk = str(item.get("pack") or "").strip()
            pref = str(item.get("prefix") or "").strip()
            if pk and pref:
                prefixes[pk] = pref
    return prefixes


def _count_pack_skills_and_rules(pack_path: Any, asset_doc: Mapping[str, Any]) -> tuple[int, int]:
    raw_skills = asset_doc.get("skills")
    raw_rules = asset_doc.get("rules")
    skills_list: list[Any] = raw_skills if isinstance(raw_skills, list) else []
    rules_list: list[Any] = raw_rules if isinstance(raw_rules, list) else []

    if not skills_list and isinstance(pack_path, Path) and (pack_path / "skills").is_dir():
        skills_count = sum(
            1 for x in (pack_path / "skills").iterdir() if x.is_dir() and (x / "SKILL.md").is_file()
        )
    else:
        skills_count = len(skills_list)

    if not rules_list and isinstance(pack_path, Path) and (pack_path / "rules").is_dir():
        rules_count = sum(1 for x in (pack_path / "rules").glob("*.md") if x.is_file())
    else:
        rules_count = len(rules_list)
    return skills_count, rules_count


def _build_pack_inventory_entry(
    pack_obj: Any,
    *,
    hub_index: _HubPackIndex,
    tools_by_pack: Mapping[str, list[str]],
    router_prefixes: Mapping[str, str],
) -> dict[str, Any]:
    pd = _to_plain_dict(pack_obj)
    name = str(pd.get("name") or getattr(pack_obj, "name", "")).strip()
    tier = str(pd.get("tier") or getattr(pack_obj, "tier", "public")).strip()
    version = str(pd.get("version") or getattr(pack_obj, "version", "0.0.0")).strip()
    protocol = str(pd.get("protocol") or getattr(pack_obj, "protocol", "")).strip()
    quarantined = bool(
        pd.get("private_quarantined", getattr(pack_obj, "private_quarantined", tier == "private"))
    )
    asset_doc = hub_index.assets_by_pack.get(name, {})
    raw_agents = asset_doc.get("agents")
    raw_wfs = asset_doc.get("workflows")
    agents_list: list[Any] = raw_agents if isinstance(raw_agents, list) else []
    wf_list: list[Any] = raw_wfs if isinstance(raw_wfs, list) else []
    skills_count, rules_count = _count_pack_skills_and_rules(getattr(pack_obj, "path", None), asset_doc)

    return {
        "tier": tier,
        "source": name,
        "name": name,
        "version": version,
        "protocol": protocol,
        "private_quarantined": quarantined,
        "mcp_tools": tools_by_pack.get(name, []),
        "skills_count": skills_count,
        "agents_count": max(hub_index.agents_count_by_pack.get(name, 0), len(agents_list)),
        "rules_count": rules_count,
        "workflows_count": max(hub_index.workflows_count_by_pack.get(name, 0), len(wf_list)),
        "palace_wings": hub_index.wings_by_pack.get(name, []),
        "data_vaults": hub_index.vaults_by_pack.get(name, []),
        "api_prefix": router_prefixes.get(name) or f"/api/v1/packs/{name}",
        "workbench_views": hub_index.views_by_pack.get(name, []),
    }


def _build_pack_inventory(
    registry: Any,
    hub: Any | None,
    mcp_tools: list[dict[str, Any]],
    mounted_routers: list[Any],
) -> list[dict[str, Any]]:
    if registry is None:
        return []
    hub_index = _index_hub_pack_metadata(hub)
    tools_by_pack = _index_tools_by_pack(mcp_tools)
    router_prefixes = _index_router_prefixes(mounted_routers)
    inventory = [
        _build_pack_inventory_entry(
            pack_obj,
            hub_index=hub_index,
            tools_by_pack=tools_by_pack,
            router_prefixes=router_prefixes,
        )
        for pack_obj in (registry.list_packs() or [])
    ]
    inventory.sort(key=lambda item: (item["tier"], item["name"]))
    return inventory


def _build_agy_budget_summary(
    config: Any,
    registry: Any,
    mcp_tool_names: Iterable[str],
) -> dict[str, Any]:
    if config is not None and registry is not None:
        try:
            from tqr.server.agy_bridge import introspect_agy_budgets
        except (ImportError, ModuleNotFoundError) as exc:
            logger.debug("agy_bridge unavailable: %s", exc)
        else:
            try:
                agy_root = getattr(config, "agy_root", None)
                data = introspect_agy_budgets(
                    config,
                    registry,
                    mcp_tool_names=list(mcp_tool_names),
                    agy_root=agy_root,
                )
                if isinstance(data, Mapping):
                    out = dict(data)
                    out.setdefault("budget_tokens", AGY_BUDGET_TOKENS)
                    return out
            except (AttributeError, OSError, RuntimeError, TypeError, ValueError) as exc:
                logger.warning("Failed to introspect AGY budgets: %s", exc)
    return {
        "budget_tokens": AGY_BUDGET_TOKENS,
        "rules_tokens": 0,
        "index_tokens": 0,
        "total_tokens": 0,
        "active_profile": getattr(config, "active_profile", "default") if config else "default",
        "packs_loaded": len(registry.list_packs()) if registry is not None else 0,
        "overflow_catalog_count": 0,
        "mcp_tool_name_limit": 64,
    }


def _build_pillars(
    *,
    kernel_tel: dict[str, Any],
    gen_tel: dict[str, Any],
    packs: list[dict[str, Any]],
    mcp_tools: list[dict[str, Any]],
    routes_count: int,
    vault_count: int,
    palace_wings_count: int,
    codecs_count: int,
    agy_budgets: dict[str, Any],
    agents_count: int,
    chains_count: int,
) -> list[dict[str, Any]]:
    metrics_by_id: dict[str, tuple[str, str]] = {
        "dual-kernel": (
            "active" if kernel_tel.get("self_test_ok") else "degraded",
            f"{kernel_tel.get('backend', 'python')} ({len(RUST_KERNEL_EXPORTS)} exports)",
        ),
        "generations-wal": (
            "active" if gen_tel.get("generation_count", 0) > 0 else "ready",
            f"{gen_tel.get('current_generation') or 'none'} ({gen_tel.get('wal_entries', 0)} WAL)",
        ),
        "merkle-root": (
            "active" if gen_tel.get("merkle_verified") else "ready",
            "verified" if gen_tel.get("merkle_verified") else str(gen_tel.get("merkle_detail", "ready")),
        ),
        "xdg-identity": ("active", str(agy_budgets.get("active_profile", "default"))),
        "pack-registry": ("active" if packs else "ready", f"{len(packs)} packs"),
        "hookspec-hub": ("active" if packs else "ready", "19 hookspecs"),
        "mcp-jsonrpc": ("active" if mcp_tools else "ready", f"{len(mcp_tools)} tools"),
        "workbench-openapi": ("active", f"{routes_count} routes"),
        "gate0-triad": ("active", "pre-exec + prevention"),
        "triad-codecs": ("active" if codecs_count else "ready", f"{codecs_count} codecs"),
        "ccm-cascade": ("active", "L0..L4 progressive"),
        "agy-budget": (
            "active",
            f"{agy_budgets.get('total_tokens', 0)}/{AGY_BUDGET_TOKENS} tok",
        ),
        "skills-overflow": (
            "active",
            f"{sum(p['skills_count'] for p in packs)}+{agy_budgets.get('overflow_catalog_count', 0)} skills",
        ),
        "rules-4rung": ("active", f"{sum(p['rules_count'] for p in packs)} rules"),
        "skill-chains": ("active" if chains_count else "ready", f"{chains_count} chains"),
        "workforce-pods": ("active" if agents_count else "ready", f"{agents_count} agents"),
        "factory-conveyor": ("active", "7 stages"),
        "kanban-meow": ("active", "7 lanes"),
        "enterprise-fsm": ("active", "7-law FSM"),
        "mempalace-ppr": (
            "active" if palace_wings_count else "ready",
            f"{palace_wings_count} wings",
        ),
        "ro-vaults": ("active" if vault_count else "ready", f"{vault_count} vaults"),
        "kaizen-exp": ("active", "EXP-* & ADRs"),
    }
    cards: list[dict[str, Any]] = []
    for idx, (pid, name, category, route) in enumerate(_PILLAR_DEFS, start=1):
        status, metric = metrics_by_id.get(pid, ("ready", "ok"))
        cards.append(
            {
                "number": idx,
                "id": pid,
                "name": name,
                "category": category,
                "status": status,
                "metric": metric,
                "route": route,
            }
        )
    return cards


def build_ecosystem_snapshot(request: Any) -> dict[str, Any]:
    """Build full OS ecosystem telemetry snapshot from live app.state or config fallback."""
    from .plugin import _read_generations_wal_telemetry, _read_kernel_telemetry

    ctx = _resolve_state(request)
    config = ctx["config"]
    registry = ctx["registry"]
    hub = _get_hub(registry)

    try:
        from tqr import __version__ as core_version
    except (ImportError, ModuleNotFoundError):
        core_version = "2.5.0"

    state_dir = getattr(config, "state_dir", None)
    gen_tel = (
        _read_generations_wal_telemetry(Path(state_dir))
        if state_dir is not None
        else {
            "current_generation": None,
            "generation_count": 0,
            "merkle_root": None,
            "merkle_verified": None,
            "merkle_detail": "no_state_dir",
            "wal_entries": 0,
        }
    )
    kernel_tel = _read_kernel_telemetry()
    kernel_tel["exports"] = list(RUST_KERNEL_EXPORTS)
    kernel_tel["exports_count"] = len(RUST_KERNEL_EXPORTS)

    mcp_tools = _collect_mcp_tools(ctx, hub)
    mcp_tool_names = [str(t.get("name") or "") for t in mcp_tools if t.get("name")]

    packs = _build_pack_inventory(registry, hub, mcp_tools, ctx["mounted_pack_routers"])
    agy_budgets = _build_agy_budget_summary(config, registry, mcp_tool_names)

    vault_count = 0
    if ctx["vault_service"] is not None:
        try:
            mounted = ctx["vault_service"].mount_vaults(materialize=False)
            if isinstance(mounted, Mapping):
                vault_count = len(mounted.get("vaults", []))
        except (AttributeError, OSError, RuntimeError, TypeError, ValueError) as exc:
            logger.warning("Failed to inspect mounted vaults: %s", exc)
            vault_count = sum(len(p["data_vaults"]) for p in packs)
    else:
        vault_count = sum(len(p["data_vaults"]) for p in packs)

    codecs_count = 0
    if ctx["gateway"] is not None and callable(getattr(ctx["gateway"], "list_codecs", None)):
        try:
            codecs_count = len(ctx["gateway"].list_codecs())
        except (AttributeError, RuntimeError, TypeError, ValueError) as exc:
            logger.warning("Failed to list gateway codecs: %s", exc)
            codecs_count = 0

    palace_wings_count = len(hub.palace_wings()) if hub is not None else 0
    agents_count = len(hub.agents()) if hub is not None else 0
    chains_count = len(hub.skill_chains()) if hub is not None else 0
    routes_count = _count_mounted_routes(ctx["app"])

    pillars = _build_pillars(
        kernel_tel=kernel_tel,
        gen_tel=gen_tel,
        packs=packs,
        mcp_tools=mcp_tools,
        routes_count=routes_count,
        vault_count=vault_count,
        palace_wings_count=palace_wings_count,
        codecs_count=codecs_count,
        agy_budgets=agy_budgets,
        agents_count=agents_count,
        chains_count=chains_count,
    )

    by_tier: dict[str, int] = {}
    for p in packs:
        t = p["tier"]
        by_tier[t] = by_tier.get(t, 0) + 1

    return {
        "version": str(core_version),
        "active_profile": str(getattr(config, "active_profile", "default") if config else "default"),
        "current_generation": gen_tel.get("current_generation"),
        "merkle_root": gen_tel.get("merkle_root"),
        "merkle_verified": gen_tel.get("merkle_verified"),
        "kernel": kernel_tel,
        "ccm_cascade": {
            "max_hook_chars": MAX_HOOK_CHARS,
            "levels": [
                {"level": "L0", "name": "Index", "budget_chars": 800, "purpose": "Always-loaded manifest & index"},
                {"level": "L1", "name": "Quick Ref", "budget_chars": 2400, "purpose": "Contracts & core CLI commands"},
                {"level": "L2", "name": "Focused", "budget_chars": 6000, "purpose": "Active workflow & domain rules"},
                {"level": "L3", "name": "Deep Spec", "budget_chars": MAX_HOOK_CHARS, "purpose": "Full SKILL.md / rule / ADR"},
                {"level": "L4", "name": "Raw Source", "budget_chars": MAX_ASSET_CHARS, "purpose": "On-demand read-only asset"},
            ],
        },
        "pillars": pillars,
        "pillars_count": len(pillars),
        "agy_budgets": agy_budgets,
        "packs": packs,
        "summary": {
            "packs_total": len(packs),
            "by_tier": by_tier,
            "mcp_tools_total": len(mcp_tools),
            "routes_total": routes_count,
            "vaults_total": vault_count,
            "palace_wings_total": palace_wings_count,
            "agents_total": agents_count,
            "skill_chains_total": chains_count,
        },
    }


def _scan_single_pack_skills(pack_obj: Any, seen: set[tuple[str, str]]) -> list[dict[str, Any]]:
    pack_name = str(getattr(pack_obj, "name", "")).strip()
    pack_path = getattr(pack_obj, "path", None)
    if not isinstance(pack_path, Path):
        return []
    skills_dir = pack_path / "skills"
    if not skills_dir.is_dir():
        return []
    found: list[dict[str, Any]] = []
    try:
        entries = sorted(skills_dir.iterdir(), key=lambda x: x.name)
    except OSError:
        return []
    for sub in entries:
        md = sub / "SKILL.md"
        if not sub.is_dir() or sub.is_symlink() or not md.is_file() or md.is_symlink():
            continue
        try:
            text = md.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        fm = _parse_frontmatter(text)
        sid = sub.name
        seen.add((pack_name, sid))
        found.append(
            {
                "id": sid,
                "name": fm.get("name") or sid,
                "pack": pack_name,
                "description": fm.get("description", ""),
                "bytes": len(text.encode("utf-8")),
                "source": "pack",
                "path": f"skills/{sid}/SKILL.md",
            }
        )
    return found


def _load_overflow_catalog_skills(config: Any, seen: set[tuple[str, str]]) -> list[dict[str, Any]]:
    data_dir = getattr(config, "data_dir", None) if config is not None else None
    if data_dir is None:
        return []
    ov_path = Path(data_dir) / "skills_overflow_catalog.json"
    if not ov_path.is_file() or ov_path.is_symlink():
        return []
    try:
        raw = json.loads(ov_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        logger.warning("Failed to read skills overflow catalog %s: %s", ov_path, exc)
        return []
    items = raw.get("skills", []) if isinstance(raw, Mapping) else []
    found: list[dict[str, Any]] = []
    for item in items:
        if not isinstance(item, Mapping):
            continue
        sid = str(item.get("id") or item.get("name") or "").strip()
        pk = str(item.get("pack") or "overflow").strip()
        if not sid or (pk, sid) in seen:
            continue
        found.append(
            {
                "id": sid,
                "name": str(item.get("name") or sid),
                "pack": pk,
                "description": str(item.get("description") or ""),
                "bytes": int(item.get("bytes", 0)),
                "source": "overflow_catalog",
                "path": str(item.get("path") or ""),
            }
        )
    return found


def _scan_pack_skills(registry: Any, config: Any) -> list[dict[str, Any]]:
    skills: list[dict[str, Any]] = []
    seen: set[tuple[str, str]] = set()
    if registry is not None:
        for p in registry.list_packs() or []:
            skills.extend(_scan_single_pack_skills(p, seen))
    skills.extend(_load_overflow_catalog_skills(config, seen))
    return skills


def _load_core_router_rule(config: Any, seen: set[tuple[str, str]]) -> dict[str, Any] | None:
    identity = getattr(config, "identity", None) if config is not None else None
    slug = str(getattr(identity, "slug", "tqr") or "tqr").strip()
    display_name = str(getattr(identity, "display_name", "TQR") or "TQR").strip()
    router_filename = f"00-{slug}-core-router.md"
    router_text: str | None = None
    data_dir = getattr(config, "data_dir", None) if config is not None else None
    if data_dir is not None:
        router_path = Path(data_dir) / "host-adapters" / "agy-plugin" / slug / "rules" / router_filename
        if router_path.is_file() and not router_path.is_symlink():
            try:
                router_text = router_path.read_text(encoding="utf-8", errors="replace")
            except OSError:
                router_text = None
    if router_text is None:
        try:
            from tqr.installer.planner import _render_agy_core_router_rule

            router_text = _render_agy_core_router_rule(slug, display_name)
        except (ImportError, ModuleNotFoundError) as exc:
            logger.debug("Core router renderer unavailable: %s", exc)
            router_text = None
        except (RuntimeError, TypeError, ValueError) as exc:
            logger.warning("Failed to render core router rule: %s", exc)
            router_text = None
    if router_text is None:
        return None
    fm = _parse_frontmatter(router_text)
    seen.add(("core", router_filename))
    return {
        "id": router_filename,
        "name": f"00-{slug}-core-router",
        "pack": "core",
        "trigger": "always_on",
        "globs": "",
        "description": fm.get("description", "Core harness router rule"),
        "bytes": len(router_text.encode("utf-8")),
        "path": f"rules/{router_filename}",
        "rung": 1,
        "rung_label": "Rung 1: Always-On",
    }


def _scan_pack_rule_file(
    pack_name: str,
    pack_root: Path,
    rel_str: str,
    seen: set[tuple[str, str]],
) -> dict[str, Any] | None:
    if not rel_str or ".." in rel_str:
        return None
    target = (pack_root / rel_str).resolve()
    if not target.is_relative_to(pack_root.resolve()) or not target.is_file():
        return None
    try:
        text = target.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return None
    fm = _parse_frontmatter(text)
    rung = _classify_rule_rung(fm)
    rid = target.name
    seen.add((pack_name, rid))
    return {
        "id": rid,
        "name": fm.get("name") or target.stem,
        "pack": pack_name,
        "trigger": fm.get("trigger", "manual"),
        "globs": fm.get("globs", ""),
        "description": fm.get("description", ""),
        "bytes": len(text.encode("utf-8")),
        "path": rel_str,
        **rung,
    }


def _scan_pack_rules(
    registry: Any,
    hub: Any | None,
    config: Any = None,
) -> list[dict[str, Any]]:
    rules: list[dict[str, Any]] = []
    pack_paths: dict[str, Path] = {}
    if registry is not None:
        for p in registry.list_packs() or []:
            pk = str(getattr(p, "name", "")).strip()
            pp = getattr(p, "path", None)
            if pk and isinstance(pp, Path):
                pack_paths[pk] = pp

    seen: set[tuple[str, str]] = set()
    core_rule = _load_core_router_rule(config, seen)
    if core_rule is not None:
        rules.append(core_rule)

    if hub is not None:
        for asset in hub.host_assets() or []:
            ad = _to_plain_dict(asset)
            pk = str(ad.get("pack") or "").strip()
            pack_root = pack_paths.get(pk)
            raw_rules = ad.get("rules")
            if not pk or not isinstance(raw_rules, list) or pack_root is None:
                continue
            for rel in raw_rules:
                rule_entry = _scan_pack_rule_file(pk, pack_root, str(rel).strip(), seen)
                if rule_entry is not None:
                    rules.append(rule_entry)
    return rules


def _matches_query(item: Mapping[str, Any], q: str) -> bool:
    if not q:
        return True
    needle = q.lower()
    for field_name in ("id", "name", "agent_id", "chain_id", "pack", "description", "role", "trigger"):
        val = item.get(field_name)
        if isinstance(val, str) and needle in val.lower():
            return True
    return False


def build_catalog_snapshot(
    request: Any,
    *,
    kind: str = "all",
    query: str = "",
) -> dict[str, Any]:
    """Return skills, agents, rules, skill_chains, and workflows filtered by kind and query."""
    ctx = _resolve_state(request)
    config = ctx["config"]
    registry = ctx["registry"]
    hub = _get_hub(registry)
    norm_kind = (kind or "all").strip().lower()
    norm_query = (query or "").strip()

    skills = (
        [s for s in _scan_pack_skills(registry, config) if _matches_query(s, norm_query)]
        if norm_kind in {"all", "skills"}
        else []
    )
    agents = (
        [
            d
            for d in (_to_plain_dict(a) for a in (hub.agents() if hub else []))
            if _matches_query(d, norm_query)
        ]
        if norm_kind in {"all", "agents"}
        else []
    )
    rules = (
        [r for r in _scan_pack_rules(registry, hub, config=config) if _matches_query(r, norm_query)]
        if norm_kind in {"all", "rules"}
        else []
    )
    skill_chains = (
        [
            d
            for d in (_to_plain_dict(c) for c in (hub.skill_chains() if hub else []))
            if _matches_query(d, norm_query)
        ]
        if norm_kind in {"all", "skill_chains"}
        else []
    )
    workflows = (
        [
            d
            for d in (_to_plain_dict(w) for w in (hub.workflows() if hub else []))
            if _matches_query(d, norm_query)
        ]
        if norm_kind in {"all", "workflows"}
        else []
    )

    return {
        "kind": norm_kind,
        "query": norm_query,
        "skills": skills,
        "agents": agents,
        "rules": rules,
        "skill_chains": skill_chains,
        "workflows": workflows,
        "counts": {
            "skills": len(skills),
            "agents": len(agents),
            "rules": len(rules),
            "skill_chains": len(skill_chains),
            "workflows": len(workflows),
        },
    }


def _validate_asset_token(raw: str, label: str) -> str:
    cleaned = str(raw or "").strip()
    if (
        not cleaned
        or ".." in cleaned
        or "\\" in cleaned
        or "\x00" in cleaned
        or cleaned.startswith("/")
        or not _SAFE_SEGMENT_RE.fullmatch(cleaned)
    ):
        raise ValueError(f"Invalid {label}: {cleaned!r}")
    return cleaned


def _resolve_pack_root(registry: Any, pack_name: str) -> Path:
    if registry is None:
        raise ValueError("Pack registry is unavailable")
    p = registry.get_pack(pack_name)
    pack_path = getattr(p, "path", None) if p is not None else None
    if not isinstance(pack_path, Path) or not pack_path.is_dir():
        raise ValueError(f"Pack not found: {pack_name!r}")
    return pack_path.resolve()


_ASSET_SUBDIR_MAP: dict[str, str] = {
    "rule": "rules",
    "agent": "agents",
    "exp": "experiences",
}


def _md_filename(safe_id: str) -> str:
    return safe_id if safe_id.endswith(".md") else f"{safe_id}.md"


def _pack_asset_candidates(
    pack_root: Path,
    norm_kind: str,
    safe_id: str,
    *,
    include_root_rule_fallback: bool = False,
) -> list[Path]:
    if norm_kind == "skill":
        return [pack_root / "skills" / safe_id / "SKILL.md"]
    fname = _md_filename(safe_id)
    if norm_kind == "exp" and not _EXP_NAME_RE.fullmatch(fname):
        return []
    subdir = _ASSET_SUBDIR_MAP[norm_kind]
    candidates = [pack_root / subdir / fname]
    if include_root_rule_fallback and norm_kind == "rule":
        candidates.append(pack_root / safe_id)
    return candidates


def _collect_data_dir_candidates(
    config: Any,
    norm_kind: str,
    safe_id: str,
) -> tuple[list[Path], list[Path]]:
    data_dir = getattr(config, "data_dir", None) if config is not None else None
    if data_dir is None or norm_kind not in {"rule", "exp"}:
        return [], []
    d_root = Path(data_dir).resolve()
    fname = _md_filename(safe_id)
    if norm_kind == "rule":
        identity = getattr(config, "identity", None)
        slug = str(getattr(identity, "slug", "tqr") or "tqr").strip()
        return [d_root], [d_root / "host-adapters" / "agy-plugin" / slug / "rules" / fname]
    if not _EXP_NAME_RE.fullmatch(fname):
        raise ValueError(f"Invalid EXP filename: {fname!r}")
    return [d_root], [d_root / "experiences" / fname]


def _resolve_asset_roots_and_candidates(
    registry: Any,
    config: Any,
    *,
    norm_kind: str,
    safe_id: str,
    pack: str | None,
) -> tuple[list[Path], list[Path]]:
    if pack and pack != "core":
        safe_pack = _validate_asset_token(pack, "pack")
        pack_root = _resolve_pack_root(registry, safe_pack)
        if norm_kind == "exp" and not _EXP_NAME_RE.fullmatch(_md_filename(safe_id)):
            raise ValueError(f"Invalid EXP filename: {_md_filename(safe_id)!r}")
        return [pack_root], _pack_asset_candidates(
            pack_root, norm_kind, safe_id, include_root_rule_fallback=True
        )

    roots, candidates = _collect_data_dir_candidates(config, norm_kind, safe_id)
    if registry is not None:
        for p in registry.list_packs() or []:
            pp = getattr(p, "path", None)
            if not isinstance(pp, Path) or not pp.is_dir():
                continue
            pr = pp.resolve()
            roots.append(pr)
            candidates.extend(_pack_asset_candidates(pr, norm_kind, safe_id))
    return roots, candidates


def read_catalog_asset(
    request: Any,
    *,
    kind: str,
    asset_id: str,
    pack: str | None = None,
) -> dict[str, Any]:
    """Path-jailed read-only Markdown reader (<= 32,000 chars) for skill|rule|agent|exp."""
    norm_kind = (kind or "").strip().lower()
    if norm_kind not in {"skill", "rule", "agent", "exp"}:
        raise ValueError(f"Unsupported asset kind: {kind!r}")

    safe_id = _validate_asset_token(asset_id, "asset_id")
    ctx = _resolve_state(request)
    roots, candidates = _resolve_asset_roots_and_candidates(
        ctx["registry"],
        ctx["config"],
        norm_kind=norm_kind,
        safe_id=safe_id,
        pack=pack,
    )

    resolved_target: Path | None = None
    for cand in candidates:
        if os.path.islink(cand) or not cand.is_file():
            continue
        real = cand.resolve()
        if any(real.is_relative_to(r) for r in roots):
            resolved_target = real
            break

    if resolved_target is None:
        raise ValueError(f"Asset not found or outside allowed root: {norm_kind}/{safe_id}")

    raw_text = resolved_target.read_text(encoding="utf-8", errors="replace")
    truncated = len(raw_text) > MAX_ASSET_CHARS
    content = raw_text[:MAX_ASSET_CHARS]
    return {
        "ok": True,
        "kind": norm_kind,
        "asset_id": safe_id,
        "pack": pack or "",
        "filename": resolved_target.name,
        "chars": len(content),
        "total_chars": len(raw_text),
        "truncated": truncated,
        "content": content,
    }


def list_mcp_tools_snapshot(request: Any) -> dict[str, Any]:
    """List all live MCP tools with their inputSchema."""
    ctx = _resolve_state(request)
    hub = _get_hub(ctx["registry"])
    tools = _collect_mcp_tools(ctx, hub)
    normalized: list[dict[str, Any]] = []
    for t in tools:
        name = str(t.get("name") or "").strip()
        if not name:
            continue
        schema = t.get("inputSchema")
        if not isinstance(schema, Mapping):
            schema = {"type": "object", "properties": {}}
        normalized.append(
            {
                "name": name,
                "description": str(t.get("description") or ""),
                "source": str(t.get("source") or "core"),
                "inputSchema": dict(schema),
            }
        )
    normalized.sort(key=lambda item: item["name"])
    return {"tools": normalized, "total": len(normalized)}


async def execute_mcp_tool_call(request: Any, payload: Mapping[str, Any]) -> dict[str, Any]:
    """Execute a loopback MCP tools/call via mcp_server.handle_jsonrpc."""
    ctx = _resolve_state(request)
    mcp_server = ctx["mcp_server"]
    if mcp_server is None or not callable(getattr(mcp_server, "handle_jsonrpc", None)):
        return {
            "ok": False,
            "error": {"code": -32001, "message": "MCP server is unavailable"},
        }

    tool_name = str(payload.get("name") or payload.get("tool") or "").strip()
    if not tool_name:
        return {
            "ok": False,
            "error": {"code": -32602, "message": "Missing required tool name"},
        }
    arguments = payload.get("arguments")
    if arguments is None:
        arguments = {}
    if not isinstance(arguments, Mapping):
        return {
            "ok": False,
            "error": {"code": -32602, "message": "Tool arguments must be a JSON object"},
        }

    rpc_request = {
        "jsonrpc": "2.0",
        "id": 1,
        "method": "tools/call",
        "params": {"name": tool_name, "arguments": dict(arguments)},
    }
    raw_resp = mcp_server.handle_jsonrpc(rpc_request)
    if inspect.isawaitable(raw_resp):
        raw_resp = await raw_resp

    if not isinstance(raw_resp, Mapping):
        return {
            "ok": False,
            "tool": tool_name,
            "error": {"code": -32603, "message": "Invalid JSON-RPC response"},
        }
    if "error" in raw_resp:
        return {
            "ok": False,
            "tool": tool_name,
            "error": raw_resp["error"],
            "jsonrpc": dict(raw_resp),
        }
    return {
        "ok": True,
        "tool": tool_name,
        "result": raw_resp.get("result"),
        "jsonrpc": dict(raw_resp),
    }

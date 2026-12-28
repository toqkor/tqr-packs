#!/usr/bin/env python3
"""Build the seal-keyed SQLite FTS5 index (`commands_fts.db`) for TQR commands.

Parses (relative to the pack root, `Path(__file__).resolve().parents[1]`):
- `quipu/commands_atlas.quipu` (curated commands + anchor edges); when absent, the
  curated `tqr_domain_commands.plugin.COMMAND_ATLAS` recipes seed the index instead
- `quipu/commands_quarantine.quipu` (17 quarantine anti-patterns; regex hints come from
  `tqr_domain_commands.plugin.get_gate0_quarantine_rules()` when available)
- `qloom/commands_router.qloom` & `qloom/weaves/*.qloom` (waves, goals, witnesses)
- `session_mining_stats.json` (`recurring_commands` & `static_entrypoints`), optional

Writes `$XDG_DATA_HOME/tqr/commands/commands_fts.db` by default (override with `--db`).
Weave waves come from `tqr.protocols.qloom.verify_weave`; seals are checked with
`tqr.protocols.quipu.compute_sha256` (stdlib fallbacks live in `_tqr_compat.py`).
"""

from __future__ import annotations

import argparse
import json
import math
import os
import re
import sqlite3
import sys
from pathlib import Path
from typing import Any

try:
    from ._tqr_compat import (
        PACK_ROOT,
        CordAlias,
        QuipuNode,
        QuipuTable,
        default_stats_path,
        parse_qloom,
        parse_quipu,
        plan_weave_waves,
        verify_seal,
        xdg_data_dir,
    )
except ImportError:
    from _tqr_compat import (  # type: ignore[no-redef]
        PACK_ROOT,
        CordAlias,
        QuipuNode,
        QuipuTable,
        default_stats_path,
        parse_qloom,
        parse_quipu,
        plan_weave_waves,
        verify_seal,
        xdg_data_dir,
    )

ATLAS_REL = Path("quipu") / "commands_atlas.quipu"
QUARANTINE_REL = Path("quipu") / "commands_quarantine.quipu"
QLOOM_REL = Path("qloom")

_KNOT_TAIL_RE = re.compile(rb'knot="((?:qloom|quipu)-[0-9a-fA-F]{12})"')
_TOKEN_RE = re.compile(r"[A-Za-z0-9_\u0400-\u04FF-]+")
_SLUG_NON_ALNUM_RE = re.compile(r"[^a-z0-9]+")

_EXCLUDED_COMMANDS: frozenset[str] = frozenset(
    {
        "gemini-env-python -c <INLINE_PY>",
        "python3 -c <INLINE_PY>",
        "python -c <INLINE_PY>",
        "/usr/bin/python3 -c <INLINE_PY>",
        "/usr/bin/python3 <SCRATCH_SCRIPT>",
        "done",
        "do",
    }
)

_COMMAND_SEMANTIC_HINTS: tuple[tuple[str, tuple[str, ...]], ...] = (
    ("mkdir", ("create", "directory", "folder", "makedirs")),
    ("ls", ("list", "directory", "files", "permissions")),
    ("rg", ("ripgrep", "search", "regex", "grep")),
    ("grep", ("search", "regex", "pattern")),
    ("cp", ("copy", "files", "duplicate", "kopiyuv")),
    ("rsync", ("copy", "sync", "files", "mirror", "kopiyuv")),
    ("mypy", ("typecheck", "types", "typing")),
    ("ruff", ("lint", "format", "linter", "test", "lint")),
    ("pytest", ("test", "tests", "unit", "test", "perevir")),
    ("git", ("git", "vcs", "commit", "diff", "status", "branch")),
    ("gh", ("github", "pr", "issue", "api")),
    ("docker", ("docker", "container", "editorial_corpus_mw_web", "editorial_corpus_mw_db", "konteyner")),
    ("curl", ("http", "fetch", "url", "request", "download")),
    ("df", ("disk", "space", "free", "storage", "dysk", "mists", "viln")),
    ("du", ("disk", "usage", "size", "dysk", "mists")),
    ("publish_article", ("upload", "publish", "wiki", "editorial_corpus", "opublik", "vyvantazh")),
    ("purgeParserCache", ("cache", "purge", "mediawiki", "kesh")),
    ("orthography", ("orthography", "orthography", "orthography")),
    ("lint_personalia", ("personalia", "biography", "personali", "biohraf")),
    ("lint_polblock", ("polblock", "derzhlad", "krayin", "politblok")),
    ("factcheck_dossier", ("factcheck", "dossier", "docling", "faktchek", "dosye")),
    ("docling", ("docling", "convert", "pdf", "docx", "mihrats", "konvert")),
    ("soffice", ("libreoffice", "convert", "docx", "rtf", "pdf", "mihrats", "konvert")),
    ("pandoc", ("pandoc", "convert", "docx", "mihrats", "konvert")),
    ("okf_ccm_lint", ("okf", "ccm", "lint", "verify", "test", "perevir", "lint")),
    ("security_gate", ("security", "gate", "sekret", "bezpek")),
    ("deploy_author_template", ("author", "template", "smw", "avtor", "shablon")),
    ("notify-author", ("author", "notify", "avtor")),
    ("backup", ("backup", "bekap", "rezerv")),
    ("check-title", ("title", "category", "branch", "haluz", "katehor", "hasl")),
    ("quipu", ("quipu", "seal", "verify", "kvipu")),
    ("qloom", ("qloom", "waves", "verify", "klum", "khvyl")),
    ("wslc_manager", ("docker", "wsl", "container", "doker", "konteyner")),
    ("mempalace", ("mempalace", "drawers", "memory", "knowledge")),
    ("tqr", ("tqr", "harness", "gate0", "battery")),
)

_QUARANTINE_REGEX_HINTS: dict[str, str] = {
    "SANDBOX_READONLY_OR_MISSING_CONDA": (
        r"(?i)(?:read-only file system|BypassSandbox|conda.*not found)"
    ),
    "INLINE_PYTHON_MULTILINE_GATE0": r"(?i)(?:INLINE_PYTHON_MULTILINE_GATE0|SyntaxError|python(?:3)?\s+-c\b)",
    "CONDA_CP314_ABI_CONFLICT": r"(?i)(?:failed building wheel|cp314|abi|clang|gcc.*error)",
    "BARE_USR_BIN_PYTHON": r"(?i)(?:/usr/bin/python|No module named)",
    "HTTP_403_MISSING_UA_HEADERS": r"(?i)(?:403\s+Forbidden|HTTP\s+Error\s+403|Cloudflare|status[=:\s]+403)",
    "PORTAL_WIKI_PREFIX_404": r"(?i)(?:editorial_corpus\.gov\.ua/wiki/|/wiki/.*404|PORTAL_WIKI_PREFIX_404)",
    "MNT_C_DISK_EXHAUSTION": r"(?i)(?:No space left on device|ENOSPC|/mnt/c)",
    "RAW_DOCX_XML_CORRUPTION": r"(?i)(?:word/document\.xml|XMLSyntaxError|RAW_DOCX_XML_CORRUPTION)",
    "SHELL_TRUE_OR_HEREDOC_INJECTION": r"(?i)(?:shell\s*=\s*True|os\.system\(|heredoc|CWE-78)",
    "PROD_SSH_SUDO_MUTATION": r"(?i)(?:PROD_SSH_SUDO_MUTATION|ssh\s+\S+.*sudo|Permission denied.*publickey)",
    "QLOOM_OVER_8000B_CEILING": r"(?i)(?:exceeded\s+8000|8000\s*chars|WIRE_CEILING|LAW_07|DOU-62577)",
    "MYSQL_RAW_NEWLINE_CORRUPTION": r"(?i)(?:mysql\s+.*-N\b|MYSQL_RAW_NEWLINE)",
    "DESTRUCTIVE_GIT_RESET": r"(?i)(?:git\s+reset\s+--hard|git\s+clean\s+-f|DESTRUCTIVE_GIT_RESET)",
    "MISSING_MODULE_OR_PYTHONPATH": r"(?i)(?:ModuleNotFoundError|ImportError|No module named)",
    "COMMAND_TIMEOUT_EXCEEDED": r"(?i)(?:TimeoutExpired|timed?\s*out|COMMAND_TIMEOUT)",
    "MISSING_FILE_OR_BAD_PATH": r"(?i)(?:No such file or directory|ENOENT|FileNotFoundError|cannot access)",
    "PERMISSION_DENIED_ACCESS": r"(?i)(?:Permission denied|EACCES|PermissionError)",
}

_WEAVE_BILINGUAL_HINTS: dict[str, str] = {
    "commands.router.v2": "router route weave atlas index summary",
    "commands.weave.env_harness_tdd": "conda gemini-env python scratch pytest unittest ruff mypy tdd test lint typecheck test perevir lint skrypt",
    "commands.weave.editorial_corpus_editorial_docling": "editorial_corpus editorial docx rtf pdf docling soffice pandoc webp eps tif stubs granka personalia lint_personalia polblock lint_polblock factcheck_dossier orthography hrank orthography personali derzhlad politblok faktchek dosye statt ilyustrats konvert",
    "commands.weave.mediawiki_portal_ops": "mediawiki wiki api.php encyclopedia.example.org publish upload mysql editorial_corpus_mw_web editorial_corpus_mw_db docker purgeParserCache security_gate author template deploy_author_template notify-author opublik vyvantazh kesh avtor shablon portal",
    "commands.weave.okf_quipu_qloom_mcp": "okf ccm quipu qloom expel experiences.db mempalace mcp verify seal knot waves kvipu klum khvyl veryfik",
    "commands.weave.git_containers_sysadmin": "git status diff commit branch gh ls rg grep find df du cp rsync backup chmod disk mist dysk bekap rezerv kopiyuv status konteyner",
    "commands.weave.quarantine_recovery": "quarantine recovery gate0 cwe-78 403 404 hook_guard 8000 inline sandbox error fail traceback karantyn pomylk vidnovlen",
}


def _slugify(text: str) -> str:
    slug = _SLUG_NON_ALNUM_RE.sub("_", text.lower()).strip("_")
    return slug[:96] or "cmd"


def _unwrap_quipu_node(node: Any) -> Any:
    if isinstance(node, CordAlias):
        return node.target
    if isinstance(node, QuipuNode):
        return _unwrap_quipu_node(node.value)
    if isinstance(node, list):
        return [_unwrap_quipu_node(item) for item in node]
    if isinstance(node, dict):
        return {str(k): _unwrap_quipu_node(v) for k, v in node.items()}
    return node


def _extract_tail_knot(path: Path) -> str:
    size = path.stat().st_size
    with path.open("rb") as fh:
        seek_pos = max(0, size - 160)
        fh.seek(seek_pos)
        tail = fh.read(160)
    match = _KNOT_TAIL_RE.search(tail)
    if not match:
        raise ValueError(f"Missing knot seal in last 160 bytes of {path}")
    return match.group(1).decode("ascii")


def _build_search_text(
    cmd: str,
    cmd_id: str,
    category: str,
    kind: str,
    purpose_uk: str = "",
    when_to_use_uk: str = "",
    context_uk: str = "",
    tags: list[str] | None = None,
) -> str:
    parts: list[str] = [
        cmd,
        cmd.replace("_", " ").replace("-", " ").replace("/", " "),
        cmd_id,
        cmd_id.replace("_", " "),
        category,
        category.replace("_", " "),
        kind,
        purpose_uk,
        when_to_use_uk,
        context_uk,
    ]
    if tags:
        parts.extend(str(t) for t in tags)
    cmd_low = cmd.lower()
    for hint_key, hint_words in _COMMAND_SEMANTIC_HINTS:
        if hint_key.lower() in cmd_low:
            parts.extend(hint_words)
    return " ".join(p for p in parts if p)


def _is_excluded_cmd(cmd: str) -> bool:
    low = cmd.lower().strip()
    if not low or cmd in _EXCLUDED_COMMANDS:
        return True
    return "<inline_py>" in low or " -c " in low or low.startswith("/usr/bin/python")


def _plugin_catalog() -> tuple[list[Any], list[dict[str, Any]]]:
    """Return curated atlas recipes and Gate-0 quarantine rules from the pack plugin."""
    try:
        from tqr_domain_commands.plugin import COMMAND_ATLAS, get_gate0_quarantine_rules
    except ImportError:
        return [], []
    return list(COMMAND_ATLAS), get_gate0_quarantine_rules()


def _plugin_atlas_rows() -> tuple[list[dict[str, Any]], dict[str, dict[str, Any]]]:
    """Seed index rows from `tqr_domain_commands.plugin.COMMAND_ATLAS` recipes."""
    recipes, _rules = _plugin_catalog()
    rows: list[dict[str, Any]] = []
    by_cmd_low: dict[str, dict[str, Any]] = {}
    for recipe in recipes:
        tags = [str(t) for t in recipe.tags]
        rec = {
            "id": f"cmd_{_slugify(recipe.id)}",
            "cmd": recipe.command,
            "category": recipe.category,
            "kind": "atlas_recipe",
            "bypass_sandbox": 0,
            "sessions_count": 0,
            "success_rate": 1.0,
            "purpose_uk": recipe.summary,
            "when_to_use_uk": "",
            "backward": [],
            "forward": [],
            "friends": [],
            "opponents": [recipe.replaces_pattern] if recipe.replaces_pattern else [],
            "utility_boost": 1.0 if recipe.read_only else 0.8,
            "search_text": _build_search_text(
                recipe.command,
                recipe.id,
                recipe.category,
                "atlas_recipe",
                purpose_uk=recipe.summary,
                tags=tags,
            ),
        }
        rows.append(rec)
        by_cmd_low[recipe.command.lower()] = rec
    return rows, by_cmd_low


def _parse_atlas_commands(
    pack_root: Path,
) -> tuple[list[dict[str, Any]], dict[str, dict[str, Any]]]:
    atlas_path = pack_root / ATLAS_REL
    if not atlas_path.is_file():
        return _plugin_atlas_rows()
    doc = parse_quipu(atlas_path.read_text(encoding="utf-8"))
    commands_node = doc.root.value["commands"]
    if not isinstance(commands_node, QuipuNode) or not isinstance(commands_node.value, dict):
        raise ValueError("Invalid commands_atlas.quipu structure: missing root.commands")

    rows: list[dict[str, Any]] = []
    by_cmd_low: dict[str, dict[str, Any]] = {}

    for short_key, entry_node in commands_node.value.items():
        if not isinstance(entry_node, QuipuNode) or not isinstance(entry_node.value, dict):
            continue
        entry_map = entry_node.value
        spec_node = entry_map.get("spec")
        if not isinstance(spec_node, QuipuNode):
            continue
        spec = _unwrap_quipu_node(spec_node)
        if not isinstance(spec, dict) or not spec.get("cmd"):
            continue

        cmd_id = spec_node.meta.anchor or f"cmd_{short_key}"
        cmd = str(spec["cmd"]).strip()
        category = str(spec.get("category", "C02_REPO_SEARCH_INSPECTION"))
        kind = str(spec.get("kind", "cli"))
        bypass_sandbox = 1 if spec.get("bypass_sandbox") else 0
        sessions_count = int(spec.get("sessions_count", 0) or 0)
        success_rate = float(spec.get("success_rate", 1.0) or 0.0)
        purpose_uk = str(spec.get("purpose_uk", "") or "")
        when_to_use_uk = str(spec.get("when_to_use_uk", "") or "")
        context_uk = str(spec.get("context_uk", "") or "")
        tags = [str(t) for t in (spec.get("tags") or [])]

        backward = [str(x) for x in (_unwrap_quipu_node(entry_map.get("backward_prereqs")) or [])]
        forward = [str(x) for x in (_unwrap_quipu_node(entry_map.get("forward_next")) or [])]
        friends = [str(x) for x in (_unwrap_quipu_node(entry_map.get("friends")) or [])]
        opponents = [str(x) for x in (spec.get("opponents") or [])]

        utility_boost = 0.65 + 0.12 * math.log1p(max(0, sessions_count)) + 0.35 * min(1.0, max(0.0, success_rate))
        search_text = _build_search_text(
            cmd=cmd,
            cmd_id=cmd_id,
            category=category,
            kind=kind,
            purpose_uk=purpose_uk,
            when_to_use_uk=when_to_use_uk,
            context_uk=context_uk,
            tags=tags,
        )

        rec = {
            "id": cmd_id,
            "cmd": cmd,
            "category": category,
            "kind": kind,
            "bypass_sandbox": bypass_sandbox,
            "sessions_count": sessions_count,
            "success_rate": success_rate,
            "purpose_uk": purpose_uk,
            "when_to_use_uk": when_to_use_uk,
            "backward": backward,
            "forward": forward,
            "friends": friends,
            "opponents": opponents,
            "utility_boost": round(utility_boost, 4),
            "search_text": search_text,
        }
        rows.append(rec)
        by_cmd_low[cmd.lower()] = rec

    return rows, by_cmd_low


_STATIC_ENTRY_GROUPS: tuple[tuple[str, str, str], ...] = (
    ("pyproject_console_scripts", "C05_TQR_HARNESS_AGENTS", ""),
    ("ai_bin", "C05_TQR_HARNESS_AGENTS", ""),
    ("ai_scripts", "C05_TQR_HARNESS_AGENTS", "gemini-env-python ~/src/tqr/scripts/"),
    ("ai_harness", "C05_TQR_HARNESS_AGENTS", "gemini-env-python ~/src/tqr/harness/"),
    ("projects_scripts", "C09_MEMPALACE_KNOWLEDGE_SYNC", "gemini-env-python ~/src/projects/scripts/"),
    ("mempalace", "C09_MEMPALACE_KNOWLEDGE_SYNC", ""),
    ("editorial_corpus_module_subcommands", "C06_editorial_corpus_PORTAL_EDITORIAL", "gemini-env-python -m editorial_corpus "),
    ("commands_md_editorial_corpus_cmds", "C06_editorial_corpus_PORTAL_EDITORIAL", "gemini-env-python -m editorial_corpus "),
    ("editorial_corpus_makefile_targets", "C04_TEST_LINT_QUALITY", "make "),
    ("editorial_corpus_scripts", "C06_editorial_corpus_PORTAL_EDITORIAL", "gemini-env-python scripts/"),
)


def _next_unique_id(used_ids: set[str], prefix: str, cmd: str) -> str:
    base = f"{prefix}_{_slugify(cmd)}"
    candidate = base
    idx = 2
    while candidate in used_ids:
        candidate = f"{base}_{idx}"
        idx += 1
    used_ids.add(candidate)
    return candidate


def _extract_cmd_neighbors(item: dict[str, Any], key: str) -> list[str]:
    return [
        str(entry.get("cmd", entry) if isinstance(entry, dict) else entry)
        for entry in item.get(key, [])
    ][:3]


def _update_existing_neighbors(
    existing: dict[str, Any], bwd: list[str], fwd: list[str]
) -> None:
    if not existing["backward"] and bwd:
        existing["backward"] = bwd
    if not existing["forward"] and fwd:
        existing["forward"] = fwd


def _build_recurring_record(
    item: dict[str, Any],
    cmd: str,
    bwd: list[str],
    fwd: list[str],
    used_ids: set[str],
) -> dict[str, Any]:
    cat = str(item.get("category") or "C02_REPO_SEARCH_INSPECTION")
    count = int(item.get("count", 0) or 0)
    raw_sr = item.get("success_rate")
    sr = 1.0 if raw_sr is None else float(raw_sr)
    cmd_low = cmd.lower()
    bypass = 1 if any(tok in cmd_low for tok in ("gemini-env", "docker", "scripts/")) else 0
    utility_boost = 0.08 * math.log1p(max(0, count)) + 0.25 * min(1.0, max(0.0, sr))
    cid = _next_unique_id(used_ids, "rec", cmd)
    return {
        "id": cid,
        "cmd": cmd,
        "category": cat,
        "kind": "recurring_mined",
        "bypass_sandbox": bypass,
        "sessions_count": count,
        "success_rate": sr,
        "purpose_uk": f"Povtoryuvana komanda sesiy ({cat}).",
        "when_to_use_uk": "",
        "backward": bwd,
        "forward": fwd,
        "friends": [],
        "opponents": [],
        "utility_boost": round(utility_boost, 4),
        "search_text": _build_search_text(cmd, cid, cat, "recurring_mined", tags=[cat.lower()]),
    }


def _merge_recurring_item(
    item: dict[str, Any],
    rows: list[dict[str, Any]],
    by_cmd_low: dict[str, dict[str, Any]],
    used_ids: set[str],
) -> None:
    cmd = str(item.get("command") or item.get("cmd") or "").strip()
    if not cmd or _is_excluded_cmd(cmd):
        return
    cmd_low = cmd.lower()
    bwd = _extract_cmd_neighbors(item, "backward_prereqs")
    fwd = _extract_cmd_neighbors(item, "forward_next")

    existing = by_cmd_low.get(cmd_low)
    if existing is not None:
        _update_existing_neighbors(existing, bwd, fwd)
        return

    rec = _build_recurring_record(item, cmd, bwd, fwd, used_ids)
    rows.append(rec)
    by_cmd_low[cmd_low] = rec


def _add_static_entry(
    rows: list[dict[str, Any]],
    by_cmd_low: dict[str, dict[str, Any]],
    used_ids: set[str],
    full_cmd: str,
    group_key: str,
    cat: str,
    desc: str,
) -> None:
    if not full_cmd or _is_excluded_cmd(full_cmd):
        return
    cmd_low = full_cmd.lower()
    existing = by_cmd_low.get(cmd_low)
    if existing is not None:
        existing["search_text"] = f"{existing['search_text']} {group_key} {desc}".strip()
        return
    cid = _next_unique_id(used_ids, "static", full_cmd)
    bypass = 1 if any(tok in cmd_low for tok in ("gemini-env", "scripts/", "tqr")) else 0
    rec = {
        "id": cid,
        "cmd": full_cmd,
        "category": cat,
        "kind": f"static:{group_key}",
        "bypass_sandbox": bypass,
        "sessions_count": 1,
        "success_rate": 1.0,
        "purpose_uk": desc,
        "when_to_use_uk": "",
        "backward": [],
        "forward": [],
        "friends": [],
        "opponents": [],
        "utility_boost": 0.80,
        "search_text": _build_search_text(
            full_cmd, cid, cat, f"static:{group_key}", purpose_uk=desc, tags=[group_key, cat.lower()]
        ),
    }
    rows.append(rec)
    by_cmd_low[cmd_low] = rec


def _merge_static_dict(
    items: dict[Any, Any],
    group_key: str,
    cat: str,
    rows: list[dict[str, Any]],
    by_cmd_low: dict[str, dict[str, Any]],
    used_ids: set[str],
) -> None:
    for pkg_name, scripts_map in items.items():
        if not isinstance(scripts_map, dict):
            continue
        for script_name in scripts_map:
            val = str(script_name).strip()
            if val:
                _add_static_entry(
                    rows, by_cmd_low, used_ids, val, group_key, cat, f"Console script ({pkg_name})"
                )


def _merge_static_group(
    items: Any,
    group_key: str,
    cat: str,
    prefix: str,
    rows: list[dict[str, Any]],
    by_cmd_low: dict[str, dict[str, Any]],
    used_ids: set[str],
) -> None:
    if isinstance(items, dict):
        _merge_static_dict(items, group_key, cat, rows, by_cmd_low, used_ids)
        return
    if not isinstance(items, list):
        return
    stripped_prefix = prefix.strip()
    for raw in items:
        val = str(raw).strip()
        if not val:
            continue
        full_cmd = (
            f"{prefix}{val}".strip() if prefix and not val.startswith(stripped_prefix) else val
        )
        _add_static_entry(
            rows, by_cmd_low, used_ids, full_cmd, group_key, cat, f"Static entrypoint ({group_key})"
        )


def _merge_session_stats(
    rows: list[dict[str, Any]],
    by_cmd_low: dict[str, dict[str, Any]],
    stats_path: Path,
) -> None:
    if not stats_path.is_file():
        return
    stats = json.loads(stats_path.read_text(encoding="utf-8"))
    used_ids = {r["id"] for r in rows}

    rels = stats.get("relationships", {})
    recurring_raw = list(rels.get("recurring_commands") or []) + list(rels.get("top_commands") or [])
    for item in recurring_raw:
        if isinstance(item, dict):
            _merge_recurring_item(item, rows, by_cmd_low, used_ids)

    static_ep = stats.get("static_entrypoints", {})
    for group_key, cat, prefix in _STATIC_ENTRY_GROUPS:
        _merge_static_group(
            static_ep.get(group_key, []), group_key, cat, prefix, rows, by_cmd_low, used_ids
        )


def _parse_rule_table(table: QuipuTable) -> list[dict[str, Any]]:
    """Map the public `quarantine_rules` @table onto rows with plugin regex hints."""
    _recipes, rules = _plugin_catalog()
    patterns = {str(r["rule_id"]): str(r["pattern"]) for r in rules}
    messages = {str(r["rule_id"]): str(r["message"]) for r in rules}
    rows: list[dict[str, Any]] = []
    for rec in table.records():
        rid = str(rec.get("rule_id") or "")
        if not rid:
            continue
        rows.append(
            {
                "id": f"quar_{_slugify(rid)}",
                "pattern_id": rid,
                "risk_class": str(rec.get("severity", "")),
                "gate0_or_cwe": str(rec.get("cwe", "")),
                "fail_count": 0,
                "context_uk": messages.get(rid, ""),
                "failure_cause_uk": "",
                "canonical_cmd": str(rec.get("remediation", "")),
                "regex_hint": patterns.get(rid, re.escape(rid)),
            }
        )
    return rows


def _parse_quarantines(pack_root: Path) -> list[dict[str, Any]]:
    quarantine_path = pack_root / QUARANTINE_REL
    if not quarantine_path.is_file():
        return []
    doc = parse_quipu(quarantine_path.read_text(encoding="utf-8"))
    table_node = doc.root.value.get("quarantine_rules")
    if (
        "quarantine" not in doc.root.value
        and isinstance(table_node, QuipuNode)
        and isinstance(table_node.value, QuipuTable)
    ):
        return _parse_rule_table(table_node.value)
    q_node = doc.root.value.get("quarantine")
    if not isinstance(q_node, QuipuNode) or not isinstance(q_node.value, dict):
        raise ValueError("Invalid commands_quarantine.quipu structure")

    rows: list[dict[str, Any]] = []
    for key, item_node in q_node.value.items():
        if not isinstance(item_node, QuipuNode):
            continue
        item = _unwrap_quipu_node(item_node)
        if not isinstance(item, dict):
            continue
        qid = item_node.meta.anchor or f"quar_{key}"
        pid = str(item.get("bad_pattern") or key.upper())
        rows.append(
            {
                "id": qid,
                "pattern_id": pid,
                "risk_class": str(item.get("risk_class", "")),
                "gate0_or_cwe": str(item.get("gate0_or_cwe", "")),
                "fail_count": int(item.get("fail_count", 0) or 0),
                "context_uk": str(item.get("context_uk", "")),
                "failure_cause_uk": str(item.get("failure_cause_uk", "")),
                "canonical_cmd": str(item.get("canonical_cmd", "")),
                "regex_hint": _QUARANTINE_REGEX_HINTS.get(pid, re.escape(pid)),
            }
        )
    return rows


def _qloom_files(pack_root: Path) -> list[Path]:
    qloom_dir = pack_root / QLOOM_REL
    router = qloom_dir / "commands_router.qloom"
    weaves = sorted((qloom_dir / "weaves").glob("*.qloom"))
    return [router, *weaves] if router.is_file() else weaves


def _load_router_categories(router_path: Path) -> dict[str, str]:
    router_cats: dict[str, str] = {}
    router_doc = parse_qloom(router_path.read_text(encoding="utf-8"))
    if not router_doc.lattice:
        return router_cats
    for rel in router_doc.lattice.relations:
        if rel.name != "weaves":
            continue
        path_idx = rel.column_index("path")
        cats_idx = rel.column_index("categories")
        if path_idx is None or cats_idx is None:
            continue
        for row in rel.rows:
            rel_p = str(row[path_idx]).strip()
            if rel_p:
                router_cats[rel_p] = str(row[cats_idx]).strip()
    return router_cats


def _extract_weave_lattice_info(doc: Any, cats_set: list[str]) -> list[str]:
    cmds_text: list[str] = []
    if not doc.lattice:
        return cmds_text
    for rel in doc.lattice.relations:
        if rel.name != "canonical_cmds":
            continue
        cat_idx = rel.column_index("category")
        cmd_idx = rel.column_index("cmd")
        for row in rel.rows:
            c_cat = str(row[cat_idx]).strip() if cat_idx is not None else ""
            c_cmd = str(row[cmd_idx]).strip() if cmd_idx is not None else ""
            if c_cat and c_cat not in cats_set:
                cats_set.append(c_cat)
            if c_cmd:
                cmds_text.append(c_cmd)
    return cmds_text


def _build_weave_search_text(
    doc: Any,
    qpath: Path,
    doc_id: str,
    cats_set: list[str],
    goal: str,
    cmds_text: list[str],
) -> str:
    mandate_text = " ".join(m.statement for m in doc.charter.mandates) if doc.charter else ""
    pulse_text = " ".join(doc.pulse.next_actions) if doc.pulse else ""
    node_text = " ".join(n.node_id for n in doc.weave.nodes) if doc.weave else ""
    bilingual = _WEAVE_BILINGUAL_HINTS.get(doc_id, "")
    fields = [
        doc_id,
        qpath.stem,
        " ".join(cats_set),
        goal,
        mandate_text,
        pulse_text,
        node_text,
        " ".join(cmds_text),
        bilingual,
    ]
    return " ".join(part for part in fields if part)


def _build_weave_record(
    qpath: Path,
    pack_root: Path,
    router_cats: dict[str, str],
    seen_ids: set[str],
) -> dict[str, Any]:
    rel_path = qpath.relative_to(pack_root).as_posix()
    doc = parse_qloom(qpath.read_text(encoding="utf-8"))
    knot = _extract_tail_knot(qpath)
    waves = plan_weave_waves(doc)
    goal = doc.charter.goal if doc.charter else ""
    has_clauses = bool(doc.contracts and doc.contracts.clauses)
    witness_argv = list(doc.contracts.clauses[0].witness_argv or []) if has_clauses else []
    cats_set = [router_cats[rel_path]] if rel_path in router_cats else []
    cmds_text = _extract_weave_lattice_info(doc, cats_set)

    raw_doc_id = doc.doc_id or qpath.stem
    doc_id = f"{raw_doc_id}#{qpath.stem}" if raw_doc_id in seen_ids else raw_doc_id
    seen_ids.add(doc_id)
    search_text = _build_weave_search_text(doc, qpath, raw_doc_id, cats_set, goal, cmds_text)
    return {
        "id": doc_id,
        "rel_path": rel_path,
        "knot": knot,
        "categories": ",".join(cats_set),
        "goal": goal,
        "waves_json": json.dumps(waves, ensure_ascii=False),
        "witness_json": json.dumps(witness_argv, ensure_ascii=False),
        "search_text": search_text,
    }


def _parse_weaves(pack_root: Path) -> list[dict[str, Any]]:
    qloom_files = _qloom_files(pack_root)
    if not qloom_files:
        return []
    router_cats = _load_router_categories(qloom_files[0])
    seen_ids: set[str] = set()
    return [_build_weave_record(qpath, pack_root, router_cats, seen_ids) for qpath in qloom_files]


def _collect_seal_manifest(pack_root: Path) -> tuple[list[tuple[str, int, str]], list[str]]:
    files = [
        p
        for p in (pack_root / ATLAS_REL, pack_root / QUARANTINE_REL)
        if p.is_file()
    ]
    files.extend(_qloom_files(pack_root))
    manifest: list[tuple[str, int, str]] = []
    invalid: list[str] = []
    for path in files:
        rel_path = path.relative_to(pack_root).as_posix()
        size_bytes = path.stat().st_size
        knot = _extract_tail_knot(path)
        if not verify_seal(path.read_text(encoding="utf-8"))["valid"]:
            invalid.append(rel_path)
        manifest.append((rel_path, size_bytes, knot))
    return manifest, invalid


def _atlas_source(pack_root: Path, atlas_count: int) -> str:
    if (pack_root / ATLAS_REL).is_file():
        return ATLAS_REL.as_posix()
    if atlas_count:
        return "tqr_domain_commands.plugin.COMMAND_ATLAS"
    return "unavailable: no commands_atlas.quipu and tqr_domain_commands is not importable"


def build_database(
    db_path: Path | None = None,
    *,
    pack_root: Path = PACK_ROOT,
    stats_path: Path | None = None,
) -> dict[str, Any]:
    """Build `commands_fts.db` atomically and return build metrics."""
    db_path = db_path or (xdg_data_dir() / "commands_fts.db")
    stats_path = stats_path or default_stats_path()
    manifest, invalid_seals = _collect_seal_manifest(pack_root)
    cmd_rows, by_cmd_low = _parse_atlas_commands(pack_root)
    atlas_count = len(cmd_rows)
    _merge_session_stats(cmd_rows, by_cmd_low, stats_path)
    quar_rows = _parse_quarantines(pack_root)
    weave_rows = _parse_weaves(pack_root)

    db_path.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = db_path.with_suffix(".db.tmp")
    if tmp_path.exists():
        tmp_path.unlink()

    con = sqlite3.connect(str(tmp_path))
    try:
        con.execute("PRAGMA journal_mode=DELETE;")
        con.execute("PRAGMA page_size=4096;")

        compile_opts = {r[0] for r in con.execute("PRAGMA compile_options").fetchall()}
        has_fts5 = "ENABLE_FTS5" in compile_opts

        con.execute(
            "CREATE TABLE seal_manifest ("
            "rel_path TEXT PRIMARY KEY, "
            "size_bytes INTEGER, "
            "knot TEXT)"
        )
        con.execute(
            "CREATE TABLE commands_meta ("
            "id TEXT PRIMARY KEY, "
            "cmd TEXT, "
            "category TEXT, "
            "kind TEXT, "
            "bypass_sandbox INTEGER, "
            "sessions_count INTEGER, "
            "success_rate REAL, "
            "purpose_uk TEXT, "
            "when_to_use_uk TEXT, "
            "backward_json TEXT, "
            "forward_json TEXT, "
            "friends_json TEXT, "
            "opponents_json TEXT, "
            "utility_boost REAL)"
        )
        if has_fts5:
            con.execute(
                "CREATE VIRTUAL TABLE commands_fts USING fts5("
                "id UNINDEXED, "
                "search_text, "
                "tokenize='unicode61 remove_diacritics 2')"
            )
        else:
            con.execute(
                "CREATE TABLE commands_tokens ("
                "token TEXT NOT NULL, "
                "id TEXT NOT NULL, "
                "PRIMARY KEY (token, id))"
            )

        con.execute(
            "CREATE TABLE weaves_table ("
            "id TEXT PRIMARY KEY, "
            "rel_path TEXT, "
            "knot TEXT, "
            "categories TEXT, "
            "goal TEXT, "
            "waves_json TEXT, "
            "witness_json TEXT, "
            "search_text TEXT)"
        )
        con.execute(
            "CREATE TABLE quarantine_table ("
            "id TEXT PRIMARY KEY, "
            "pattern_id TEXT, "
            "risk_class TEXT, "
            "gate0_or_cwe TEXT, "
            "fail_count INTEGER, "
            "context_uk TEXT, "
            "failure_cause_uk TEXT, "
            "canonical_cmd TEXT, "
            "regex_hint TEXT)"
        )

        con.executemany(
            "INSERT INTO seal_manifest (rel_path, size_bytes, knot) VALUES (?, ?, ?)",
            manifest,
        )

        con.executemany(
            "INSERT INTO commands_meta ("
            "id, cmd, category, kind, bypass_sandbox, sessions_count, success_rate, "
            "purpose_uk, when_to_use_uk, backward_json, forward_json, friends_json, "
            "opponents_json, utility_boost"
            ") VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            [
                (
                    r["id"],
                    r["cmd"],
                    r["category"],
                    r["kind"],
                    r["bypass_sandbox"],
                    r["sessions_count"],
                    r["success_rate"],
                    r["purpose_uk"],
                    r["when_to_use_uk"],
                    json.dumps(r["backward"], ensure_ascii=False),
                    json.dumps(r["forward"], ensure_ascii=False),
                    json.dumps(r["friends"], ensure_ascii=False),
                    json.dumps(r["opponents"], ensure_ascii=False),
                    r["utility_boost"],
                )
                for r in cmd_rows
            ],
        )

        if has_fts5:
            con.executemany(
                "INSERT INTO commands_fts (id, search_text) VALUES (?, ?)",
                [(r["id"], r["search_text"]) for r in cmd_rows],
            )
        else:
            token_pairs: set[tuple[str, str]] = set()
            for r in cmd_rows:
                for tok in _TOKEN_RE.findall(r["search_text"].lower()):
                    if len(tok) >= 2:
                        token_pairs.add((tok, r["id"]))
            con.executemany(
                "INSERT OR IGNORE INTO commands_tokens (token, id) VALUES (?, ?)",
                list(token_pairs),
            )

        con.executemany(
            "INSERT INTO weaves_table ("
            "id, rel_path, knot, categories, goal, waves_json, witness_json, search_text"
            ") VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            [
                (
                    w["id"],
                    w["rel_path"],
                    w["knot"],
                    w["categories"],
                    w["goal"],
                    w["waves_json"],
                    w["witness_json"],
                    w["search_text"],
                )
                for w in weave_rows
            ],
        )

        con.executemany(
            "INSERT INTO quarantine_table ("
            "id, pattern_id, risk_class, gate0_or_cwe, fail_count, "
            "context_uk, failure_cause_uk, canonical_cmd, regex_hint"
            ") VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
            [
                (
                    q["id"],
                    q["pattern_id"],
                    q["risk_class"],
                    q["gate0_or_cwe"],
                    q["fail_count"],
                    q["context_uk"],
                    q["failure_cause_uk"],
                    q["canonical_cmd"],
                    q["regex_hint"],
                )
                for q in quar_rows
            ],
        )

        con.commit()
        con.execute("VACUUM;")
    finally:
        con.close()

    os.replace(tmp_path, db_path)
    return {
        "db_path": str(db_path),
        "db_size_bytes": db_path.stat().st_size,
        "has_fts5": has_fts5,
        "seal_manifest_count": len(manifest),
        "invalid_seals": invalid_seals,
        "atlas_source": _atlas_source(pack_root, atlas_count),
        "stats_path": str(stats_path) if stats_path.is_file() else None,
        "atlas_commands_count": atlas_count,
        "total_commands_count": len(cmd_rows),
        "weaves_count": len(weave_rows),
        "quarantines_count": len(quar_rows),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Build the seal-keyed SQLite FTS5 commands index from pack QUIPU/QLOOM data."
    )
    parser.add_argument(
        "--pack-root", type=Path, default=PACK_ROOT, help="commands pack root (default: %(default)s)"
    )
    parser.add_argument(
        "--db",
        type=Path,
        default=None,
        help="output DB path (default: $XDG_DATA_HOME/tqr/commands/commands_fts.db)",
    )
    parser.add_argument(
        "--stats",
        type=Path,
        default=None,
        help="session_mining_stats.json (default: XDG output, then pack data/)",
    )
    args = parser.parse_args(argv)
    stats = build_database(args.db, pack_root=args.pack_root.resolve(), stats_path=args.stats)
    print(json.dumps(stats, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())

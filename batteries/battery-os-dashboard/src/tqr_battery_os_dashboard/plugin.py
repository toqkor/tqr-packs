"""Self-contained harness-pack/v1.1 plugin for live read-only OS dashboard telemetry."""

from __future__ import annotations

import hashlib
import html
import json
import os
import platform
import re
import tomllib
from collections.abc import Callable, Mapping, Sequence
from pathlib import Path
from typing import TYPE_CHECKING, Any, TypeVar

_F = TypeVar("_F", bound=Callable[..., Any])
_HOOKIMPL_ATTR = "_harness_pack_v1_impl"

if TYPE_CHECKING:
    from fastapi import Request

    def hookimpl(function: _F) -> _F: ...
else:
    try:
        from fastapi import Request
    except ImportError:
        Request = Any

    try:
        from tqr.sdk import hookimpl
    except ImportError:

        def hookimpl(function: _F) -> _F:
            setattr(function, _HOOKIMPL_ATTR, {})
            return function


BATTERY_NAME = "battery-os-dashboard"
PACK_NAME = BATTERY_NAME
BATTERY_VERSION = "2.5.0"
PACK_PROTOCOL = "harness-pack/v1.1"
MAX_HOOK_CHARS = 8000
VIEW_ID = "pack-battery-os-dashboard"
VIEW_ROUTE = "#view=pack-battery-os-dashboard"
VIEW_ENDPOINT = "/api/v1/packs/battery-os-dashboard/status"

FACTORY_STAGES: tuple[str, ...] = (
    "intake",
    "spec",
    "qloom-wave",
    "implement",
    "holdout-qa",
    "doc-publish",
    "release",
)

_GENERATION_RE = re.compile(r"^gen-(\d{4,})$")
_HEX64_RE = re.compile(r"^[0-9a-f]{64}$")
_STATIC_SEGMENT_RE = re.compile(r"^[A-Za-z0-9._-]+$")
_STATIC_MIME_TYPES: dict[str, str] = {
    ".css": "text/css; charset=utf-8",
    ".js": "application/javascript; charset=utf-8",
    ".svg": "image/svg+xml",
    ".json": "application/json; charset=utf-8",
}
_STATIC_DIR: Path = Path(__file__).resolve().parent / "static"


def load_static_asset(
    asset_path: str,
    *,
    static_dir: Path | None = None,
) -> tuple[int, bytes, str, dict[str, str]]:
    """Load a path-jailed read-only static asset strictly inside static/."""
    nosniff_headers = {"X-Content-Type-Options": "nosniff"}
    json_mime = "application/json; charset=utf-8"

    if not isinstance(asset_path, str) or not asset_path or asset_path != asset_path.strip():
        return 400, b'{"detail":"Invalid static asset path"}', json_mime, nosniff_headers
    if (
        "\x00" in asset_path
        or "\\" in asset_path
        or asset_path.startswith("/")
        or ".." in asset_path
    ):
        return 400, b'{"detail":"Path traversal or invalid characters rejected"}', json_mime, nosniff_headers

    parts = asset_path.split("/")
    for part in parts:
        if not part or part in {".", ".."} or not _STATIC_SEGMENT_RE.fullmatch(part):
            return 400, b'{"detail":"Invalid path segment"}', json_mime, nosniff_headers

    base_dir = (Path(static_dir) if static_dir is not None else _STATIC_DIR).resolve()
    if not base_dir.is_dir():
        return 404, b'{"detail":"Static directory not found"}', json_mime, nosniff_headers

    current = base_dir
    for part in parts:
        current = current / part
        if current.is_symlink():
            return 403, b'{"detail":"Symlink access forbidden"}', json_mime, nosniff_headers

    if not current.exists() or not current.is_file():
        return 404, b'{"detail":"Static asset not found"}', json_mime, nosniff_headers

    resolved = current.resolve()
    if not resolved.is_relative_to(base_dir):
        return 403, b'{"detail":"Path outside static root forbidden"}', json_mime, nosniff_headers

    suffix = resolved.suffix.lower()
    media_type = _STATIC_MIME_TYPES.get(suffix)
    if media_type is None:
        return 403, b'{"detail":"Unsupported static asset media type"}', json_mime, nosniff_headers

    try:
        payload = resolved.read_bytes()
    except OSError:
        return 404, b'{"detail":"Static asset unreadable"}', json_mime, nosniff_headers

    etag = f'"{hashlib.sha256(payload).hexdigest()[:32]}"'
    headers = {
        "ETag": etag,
        "Cache-Control": "public, max-age=300",
        "X-Content-Type-Options": "nosniff",
    }
    return 200, payload, media_type, headers
_SKIP_SCAN_DIRS: frozenset[str] = frozenset(
    {
        ".git",
        ".hg",
        ".svn",
        "__pycache__",
        ".pytest_cache",
        ".mypy_cache",
        ".ruff_cache",
        ".venv",
        "venv",
        "node_modules",
        "build",
        "dist",
        "target",
    }
)


def sanitize_display_name(raw_name: str | None) -> str:
    """Normalize and escape a white-label OS display name for safe rendering."""
    cleaned = str(raw_name or "TQR").strip()
    if not cleaned:
        cleaned = "TQR"
    return html.escape(cleaned[:48], quote=True)


def _resolve_xdg_dir(env_var: str, fallback_rel: tuple[str, ...], slug: str) -> Path:
    env_val = os.environ.get(env_var)
    base = Path(env_val).expanduser() if env_val else Path.home().joinpath(*fallback_rel)
    return base / slug


def _resolve_config_dir(config_dir: Path | None, slug: str) -> Path:
    if config_dir is not None:
        return Path(config_dir).expanduser()
    env_prefix = slug.upper().replace("-", "_")
    for key in (f"{env_prefix}_CONFIG_DIR", "HARNESS_CONFIG_DIR"):
        override = os.environ.get(key)
        if override:
            return Path(override).expanduser()
    return _resolve_xdg_dir("XDG_CONFIG_HOME", (".config",), slug)


def _nonempty_str(mapping: Mapping[str, Any], key: str) -> str | None:
    val = mapping.get(key)
    if isinstance(val, str) and val.strip():
        return val.strip()
    return None


def _parse_identity_toml(
    identity_file: Path,
    state: dict[str, Any],
    parse_errors: list[str],
) -> None:
    try:
        ident_doc = tomllib.loads(identity_file.read_text(encoding="utf-8"))
    except (OSError, tomllib.TOMLDecodeError) as exc:
        parse_errors.append(f"identity.toml: {exc}")
        return
    fw = ident_doc.get("framework") if isinstance(ident_doc.get("framework"), dict) else ident_doc
    if not isinstance(fw, dict):
        return
    for src_key, dst_key in (
        ("display_name", "display_name"),
        ("slug", "slug"),
        ("pack_protocol", "pack_protocol"),
    ):
        cleaned = _nonempty_str(fw, src_key)
        if cleaned is not None:
            state[dst_key] = cleaned


def _apply_config_paths(paths: Mapping[str, Any], state: dict[str, Any]) -> None:
    for key in ("state_dir", "data_dir"):
        val = _nonempty_str(paths, key)
        if val is not None:
            state[key] = str(Path(val).expanduser())
    raw_search = paths.get("packs_search_paths")
    if isinstance(raw_search, list):
        state["packs_search_paths"] = [
            str(Path(item).expanduser())
            for item in raw_search
            if isinstance(item, str) and item.strip()
        ]


def _parse_config_toml(
    config_file: Path,
    state: dict[str, Any],
    parse_errors: list[str],
) -> None:
    try:
        cfg_doc = tomllib.loads(config_file.read_text(encoding="utf-8"))
    except (OSError, tomllib.TOMLDecodeError) as exc:
        parse_errors.append(f"config.toml: {exc}")
        return

    prof = cfg_doc.get("profile")
    if isinstance(prof, dict):
        state["active_profile"] = _nonempty_str(prof, "active") or state["active_profile"]
        state["mode"] = _nonempty_str(prof, "mode") or state["mode"]
        if isinstance(prof.get("preserve_legacy_ai"), bool):
            state["preserve_legacy_ai"] = prof["preserve_legacy_ai"]

    paths = cfg_doc.get("paths")
    if isinstance(paths, dict):
        _apply_config_paths(paths, state)

    bat = cfg_doc.get("batteries")
    if isinstance(bat, dict) and isinstance(bat.get("enabled"), list):
        state["enabled_batteries"] = [
            item.strip() for item in bat["enabled"] if isinstance(item, str) and item.strip()
        ]

    srv = cfg_doc.get("server")
    if isinstance(srv, dict) and isinstance(srv.get("port"), int) and not isinstance(srv.get("port"), bool):
        state["server_port"] = srv["port"]

    adapters = cfg_doc.get("host_adapters")
    if (
        isinstance(adapters, dict)
        and isinstance(adapters.get("max_hook_chars"), int)
        and not isinstance(adapters.get("max_hook_chars"), bool)
    ):
        state["max_hook_chars"] = max(1, min(adapters["max_hook_chars"], MAX_HOOK_CHARS))


def _read_xdg_config_telemetry(config_dir: Path | None, slug: str) -> dict[str, Any]:
    """Read declarative XDG config/identity metadata strictly read-only (never secrets)."""
    resolved_cfg = _resolve_config_dir(config_dir, slug)
    default_state = _resolve_xdg_dir("XDG_STATE_HOME", (".local", "state"), slug)
    default_data = _resolve_xdg_dir("XDG_DATA_HOME", (".local", "share"), slug)

    state: dict[str, Any] = {
        "display_name": "TQR",
        "slug": slug,
        "active_profile": "default",
        "mode": "modular",
        "pack_protocol": PACK_PROTOCOL,
        "server_port": 8010,
        "max_hook_chars": MAX_HOOK_CHARS,
        "enabled_batteries": [],
        "packs_search_paths": [],
        "state_dir": str(default_state),
        "data_dir": str(default_data),
        "preserve_legacy_ai": True,
    }
    parse_errors: list[str] = []

    identity_file = resolved_cfg / "identity.toml"
    config_file = resolved_cfg / "config.toml"
    packs_lock = resolved_cfg / "packs.lock"

    identity_present = identity_file.is_file() and not identity_file.is_symlink()
    config_present = config_file.is_file() and not config_file.is_symlink()
    packs_lock_present = packs_lock.is_file() and not packs_lock.is_symlink()

    if identity_present:
        _parse_identity_toml(identity_file, state, parse_errors)
    if config_present:
        _parse_config_toml(config_file, state, parse_errors)

    return {
        "config_dir": str(resolved_cfg),
        "config_present": config_present,
        "identity_present": identity_present,
        "packs_lock_present": packs_lock_present,
        "display_name": sanitize_display_name(str(state["display_name"])),
        "slug": state["slug"],
        "active_profile": state["active_profile"],
        "mode": state["mode"],
        "pack_protocol": state["pack_protocol"],
        "server_port": state["server_port"],
        "max_hook_chars": state["max_hook_chars"],
        "enabled_batteries": state["enabled_batteries"],
        "packs_search_paths": state["packs_search_paths"],
        "state_dir": state["state_dir"],
        "data_dir": state["data_dir"],
        "preserve_legacy_ai": state["preserve_legacy_ai"],
        "parse_errors": parse_errors,
    }


def _verify_generation_read_only(gen_dir: Path) -> tuple[bool, str | None, str]:
    """Verify a generation directory's Merkle root read-only via tqr-core or stdlib fallback."""
    manifest_path = gen_dir / "manifest.json"
    if not manifest_path.is_file() or manifest_path.is_symlink():
        return False, None, "missing_manifest"

    recorded_root: str | None = None
    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        if isinstance(manifest, dict) and isinstance(manifest.get("merkle_root"), str):
            recorded_root = manifest["merkle_root"].strip()
    except (OSError, json.JSONDecodeError) as exc:
        return False, None, f"invalid_manifest: {exc}"

    try:
        from tqr.lifecycle.generations import verify_generation_merkle

        ok, detail = verify_generation_merkle(gen_dir)
        return bool(ok), recorded_root, str(detail)
    except ImportError:
        if recorded_root and _HEX64_RE.fullmatch(recorded_root):
            return True, recorded_root, "manifest_hex64_present"
        return False, recorded_root, "invalid_merkle_root_format"


def _read_current_generation_link(state_dir: Path) -> tuple[str | None, bool]:
    current_link = state_dir / "current"
    if not current_link.is_symlink():
        return None, False
    try:
        target_name = Path(os.readlink(current_link)).name
    except OSError:
        return None, False
    if _GENERATION_RE.fullmatch(target_name):
        return target_name, True
    return None, False


def _collect_generation_entries(gens_dir: Path) -> list[tuple[int, str, Path]]:
    if not gens_dir.is_dir():
        return []
    entries: list[tuple[int, str, Path]] = []
    try:
        for child in gens_dir.iterdir():
            if not child.is_dir() or child.is_symlink():
                continue
            match = _GENERATION_RE.fullmatch(child.name)
            if match:
                entries.append((int(match.group(1)), child.name, child))
    except OSError:
        return []
    entries.sort(key=lambda item: item[0])
    return entries


def _read_wal_summary(wal_path: Path) -> dict[str, Any]:
    summary: dict[str, Any] = {
        "entries": 0,
        "corrupt_lines": 0,
        "last_action": None,
        "last_tx_id": None,
        "head_hash": None,
    }
    if not wal_path.is_file() or wal_path.is_symlink():
        return summary
    try:
        raw_lines = wal_path.read_text(encoding="utf-8").splitlines()
    except OSError:
        summary["corrupt_lines"] = 1
        return summary
    for raw_line in raw_lines:
        stripped = raw_line.strip()
        if not stripped:
            continue
        try:
            entry = json.loads(stripped)
        except json.JSONDecodeError:
            summary["corrupt_lines"] += 1
            continue
        if not isinstance(entry, dict):
            summary["corrupt_lines"] += 1
            continue
        summary["entries"] += 1
        if isinstance(entry.get("action"), str):
            summary["last_action"] = entry["action"]
        if isinstance(entry.get("tx_id"), str):
            summary["last_tx_id"] = entry["tx_id"]
        if isinstance(entry.get("entry_hash"), str):
            summary["head_hash"] = entry["entry_hash"]
    return summary


def _count_backup_dirs(backups_dir: Path) -> int:
    if not backups_dir.is_dir():
        return 0
    try:
        return sum(1 for child in backups_dir.iterdir() if child.is_dir() and not child.is_symlink())
    except OSError:
        return 0


def _read_generations_wal_telemetry(state_dir: Path) -> dict[str, Any]:
    """Inspect generations/, current symlink, wal.jsonl, and backups/ strictly read-only."""
    state_present = state_dir.is_dir()
    current_generation, atomic_swap = _read_current_generation_link(state_dir)
    gens_dir = state_dir / "generations"
    gen_entries = _collect_generation_entries(gens_dir)

    latest_generation = gen_entries[-1][1] if gen_entries else None
    active_dir: Path | None = None
    if current_generation is not None:
        cand = gens_dir / current_generation
        if cand.is_dir() and not cand.is_symlink():
            active_dir = cand
    elif gen_entries:
        active_dir = gen_entries[-1][2]

    merkle_verified: bool | None = None
    merkle_root: str | None = None
    merkle_detail = "no_generations"
    if active_dir is not None:
        merkle_verified, merkle_root, merkle_detail = _verify_generation_read_only(active_dir)

    wal_summary = _read_wal_summary(state_dir / "wal.jsonl")
    return {
        "state_dir": str(state_dir),
        "state_present": state_present,
        "current_generation": current_generation,
        "latest_generation": latest_generation,
        "generation_count": len(gen_entries),
        "atomic_swap": atomic_swap,
        "merkle_verified": merkle_verified,
        "merkle_root": merkle_root,
        "merkle_detail": merkle_detail,
        "wal_entries": wal_summary["entries"],
        "wal_corrupt_lines": wal_summary["corrupt_lines"],
        "wal_last_action": wal_summary["last_action"],
        "wal_last_tx_id": wal_summary["last_tx_id"],
        "wal_head_hash": wal_summary["head_hash"],
        "backup_count": _count_backup_dirs(state_dir / "backups"),
    }


def _iter_pack_manifests_bounded(search_root: Path) -> list[Path]:
    """Locate pack.toml manifests up to depth 2 under search_root without following symlinks."""
    manifests: list[Path] = []
    if not search_root.is_dir() or search_root.is_symlink():
        return manifests

    direct = search_root / "pack.toml"
    if direct.is_file() and not direct.is_symlink():
        manifests.append(direct)

    try:
        level1 = sorted(search_root.iterdir(), key=lambda p: p.name)
    except OSError:
        return manifests

    for child in level1:
        if not child.is_dir() or child.is_symlink() or child.name in _SKIP_SCAN_DIRS:
            continue
        m1 = child / "pack.toml"
        if m1.is_file() and not m1.is_symlink():
            manifests.append(m1)
            continue
        try:
            level2 = sorted(child.iterdir(), key=lambda p: p.name)
        except OSError:
            continue
        for grand in level2:
            if not grand.is_dir() or grand.is_symlink() or grand.name in _SKIP_SCAN_DIRS:
                continue
            m2 = grand / "pack.toml"
            if m2.is_file() and not m2.is_symlink():
                manifests.append(m2)
    return manifests


def _scan_pack_asset_budget(pack_root: Path) -> tuple[int, int]:
    """Return (max_chars_observed, over_budget_count) for skills/ and rules/ under pack_root."""
    max_chars = 0
    over_budget = 0
    for subdir in ("skills", "rules"):
        folder = pack_root / subdir
        if not folder.is_dir() or folder.is_symlink():
            continue
        try:
            for item in sorted(folder.rglob("*.md")):
                if not item.is_file() or item.is_symlink():
                    continue
                size = len(item.read_text(encoding="utf-8"))
                if size > max_chars:
                    max_chars = size
                if size > MAX_HOOK_CHARS:
                    over_budget += 1
        except (OSError, UnicodeDecodeError):
            continue
    return max_chars, over_budget


def _read_packs_telemetry(
    search_paths: Sequence[Path],
    enabled_batteries: Sequence[str],
) -> dict[str, Any]:
    """Inspect discovered pack.toml manifests and host asset budgets strictly read-only."""
    seen: dict[str, dict[str, Any]] = {}
    manifest_errors: list[str] = []
    max_asset_chars = 0
    over_budget_assets = 0

    for root in search_paths:
        for manifest_path in _iter_pack_manifests_bounded(root):
            try:
                parsed = tomllib.loads(manifest_path.read_text(encoding="utf-8"))
            except (OSError, tomllib.TOMLDecodeError) as exc:
                manifest_errors.append(f"{manifest_path.name}: {exc}")
                continue
            table = parsed.get("pack") if isinstance(parsed.get("pack"), dict) else parsed
            if not isinstance(table, dict):
                continue
            name = str(table.get("name", "")).strip()
            if not name or name in seen:
                continue
            tier = str(table.get("tier", "public")).strip()
            protocol = str(table.get("pack_protocol") or table.get("protocol") or "").strip()
            quarantined = bool(table.get("private_quarantined", tier == "private"))
            seen[name] = {
                "name": name,
                "tier": tier,
                "protocol": protocol,
                "private_quarantined": quarantined,
            }
            pack_max, pack_over = _scan_pack_asset_budget(manifest_path.parent)
            if pack_max > max_asset_chars:
                max_asset_chars = pack_max
            over_budget_assets += pack_over

    by_tier: dict[str, int] = {"battery": 0, "public": 0, "private": 0}
    protocols_set: set[str] = set()
    quarantined_count = 0
    for info in seen.values():
        tier_key = str(info["tier"])
        by_tier[tier_key] = by_tier.get(tier_key, 0) + 1
        if info["protocol"]:
            protocols_set.add(str(info["protocol"]))
        if info["private_quarantined"]:
            quarantined_count += 1

    return {
        "search_paths_checked": len(search_paths),
        "packs_discovered": len(seen),
        "pack_names": sorted(seen),
        "by_tier": by_tier,
        "protocols": sorted(protocols_set),
        "quarantined_count": quarantined_count,
        "enabled_batteries_count": len(enabled_batteries),
        "max_asset_chars_observed": max_asset_chars,
        "over_budget_assets": over_budget_assets,
        "manifest_errors": manifest_errors,
    }


def _read_kernel_telemetry() -> dict[str, Any]:
    """Probe the active kernel backend (Rust C-ABI or pure-Python fallback) read-only."""
    probe_bytes = b"tqr-os-dashboard-health"
    expected_digest = hashlib.sha256(probe_bytes).hexdigest()

    try:
        from tqr.kernel import (
            find_rust_library_path,
            get_kernel,
            get_kernel_backend_name,
            is_rust_available,
        )

        backend = str(get_kernel_backend_name())
        rust_avail = bool(is_rust_available())
        rust_lib_found = find_rust_library_path() is not None
        actual_digest = str(get_kernel().sha256_hex(probe_bytes))
        self_test_ok = actual_digest == expected_digest
    except ImportError:
        backend = "python"
        rust_avail = False
        rust_lib_found = False
        self_test_ok = True

    return {
        "backend": backend,
        "rust_available": rust_avail,
        "rust_library_found": rust_lib_found,
        "self_test_ok": self_test_ok,
        "python_version": platform.python_version(),
    }


def collect_live_os_telemetry(
    *,
    config_dir: Path | None = None,
    state_dir: Path | None = None,
    packs_search_paths: Sequence[Path] | None = None,
    slug: str = "tqr",
) -> dict[str, Any]:
    """Aggregate live read-only XDG config, generations/WAL, packs, and kernel telemetry."""
    cfg_tel = _read_xdg_config_telemetry(config_dir, slug)
    resolved_state = (
        Path(state_dir).expanduser()
        if state_dir is not None
        else Path(str(cfg_tel["state_dir"]))
    )
    gen_tel = _read_generations_wal_telemetry(resolved_state)

    if packs_search_paths is not None:
        resolved_search = [Path(p).expanduser() for p in packs_search_paths]
    else:
        resolved_search = [Path(p) for p in cfg_tel["packs_search_paths"]]

    packs_tel = _read_packs_telemetry(resolved_search, cfg_tel["enabled_batteries"])
    kernel_tel = _read_kernel_telemetry()

    degraded = (
        bool(cfg_tel["parse_errors"])
        or gen_tel["merkle_verified"] is False
        or int(gen_tel["wal_corrupt_lines"]) > 0
        or int(packs_tel["over_budget_assets"]) > 0
        or bool(packs_tel["manifest_errors"])
        or not bool(kernel_tel["self_test_ok"])
    )
    has_live_state = (
        bool(cfg_tel["config_present"])
        or int(gen_tel["generation_count"]) > 0
        or int(packs_tel["packs_discovered"]) > 0
    )

    if degraded:
        health = "degraded"
    elif has_live_state:
        health = "healthy"
    else:
        health = "ready_defaults"

    return {
        "read_only": True,
        "health": health,
        "config": cfg_tel,
        "generations": gen_tel,
        "packs": packs_tel,
        "kernel": kernel_tel,
    }


def build_telemetry_widgets(
    *,
    display_name: str = "TQR",
    profile: str = "default",
    kernel_backend: str = "python",
    packs_count: int = 0,
    hook_ceiling_chars: int = MAX_HOOK_CHARS,
    live_telemetry: Mapping[str, Any] | None = None,
) -> list[dict[str, Any]]:
    """Build white-labeled OS telemetry widget cards backed by live or supplied metrics."""
    safe_brand = sanitize_display_name(display_name)
    clamped_ceiling = max(1, min(int(hook_ceiling_chars), MAX_HOOK_CHARS))
    safe_packs = max(0, int(packs_count))
    safe_profile = html.escape(str(profile or "default").strip()[:32] or "default", quote=True)
    safe_kernel = html.escape(str(kernel_backend or "python").strip()[:32] or "python", quote=True)

    cfg_tel: Mapping[str, Any] = (
        live_telemetry.get("config", {}) if isinstance(live_telemetry, Mapping) else {}
    )
    gen_tel: Mapping[str, Any] = (
        live_telemetry.get("generations", {}) if isinstance(live_telemetry, Mapping) else {}
    )
    packs_tel: Mapping[str, Any] = (
        live_telemetry.get("packs", {}) if isinstance(live_telemetry, Mapping) else {}
    )
    kernel_tel: Mapping[str, Any] = (
        live_telemetry.get("kernel", {}) if isinstance(live_telemetry, Mapping) else {}
    )

    health_status = (
        str(live_telemetry.get("health", "ready_defaults"))
        if isinstance(live_telemetry, Mapping)
        else "ready_defaults"
    )
    observed_asset_chars = int(packs_tel.get("max_asset_chars_observed", 0))
    over_budget_assets = int(packs_tel.get("over_budget_assets", 0))

    return [
        {
            "id": "os-kernel-health",
            "title": f"{safe_brand} OS Kernel Health",
            "kind": "status_card",
            "source_endpoint": "/health",
            "metrics": {
                "kernel_backend": safe_kernel,
                "rust_available": bool(kernel_tel.get("rust_available", False)),
                "self_test_ok": bool(kernel_tel.get("self_test_ok", True)),
                "active_profile": safe_profile,
                "config_present": bool(cfg_tel.get("config_present", False)),
                "status": health_status,
            },
        },
        {
            "id": "os-generation-timeline",
            "title": f"{safe_brand} OS Generation Timeline",
            "kind": "timeline_card",
            "source_endpoint": "/api/v1/os/generations",
            "metrics": {
                "current_generation": gen_tel.get("current_generation"),
                "generation_count": int(gen_tel.get("generation_count", 0)),
                "atomic_swap": bool(gen_tel.get("atomic_swap", False)),
                "merkle_verified": gen_tel.get("merkle_verified"),
                "wal_entries": int(gen_tel.get("wal_entries", 0)),
                "backup_count": int(gen_tel.get("backup_count", 0)),
            },
        },
        {
            "id": "os-pack-inventory",
            "title": f"{safe_brand} OS Pack Inventory",
            "kind": "counter_card",
            "source_endpoint": "/api/v1/packs",
            "metrics": {
                "packs_loaded": safe_packs,
                "by_tier": dict(
                    packs_tel.get("by_tier", {"battery": 0, "public": 0, "private": 0})
                ),
                "quarantined_count": int(packs_tel.get("quarantined_count", 0)),
                "wire_protocol": PACK_PROTOCOL,
            },
        },
        {
            "id": "os-hook-budget-meter",
            "title": f"{safe_brand} OS Hook Budget Meter",
            "kind": "gauge_card",
            "source_endpoint": "/api/v1/control-plane/hooks",
            "metrics": {
                "max_hook_chars": clamped_ceiling,
                "observed_max_asset_chars": observed_asset_chars,
                "over_budget_assets": over_budget_assets,
                "within_ceiling": clamped_ceiling <= MAX_HOOK_CHARS and over_budget_assets == 0,
            },
        },
    ]


def build_dashboard_status(
    *,
    display_name: str | None = None,
    profile: str | None = None,
    kernel_backend: str | None = None,
    packs_count: int | None = None,
    config_dir: Path | None = None,
    state_dir: Path | None = None,
    packs_search_paths: Sequence[Path] | None = None,
    slug: str = "tqr",
) -> dict[str, Any]:
    """Assemble live read-only white-labeled OS dashboard status and telemetry widgets."""
    live = collect_live_os_telemetry(
        config_dir=config_dir,
        state_dir=state_dir,
        packs_search_paths=packs_search_paths,
        slug=slug,
    )
    cfg_tel = live["config"]
    kernel_tel = live["kernel"]
    packs_tel = live["packs"]

    effective_brand = sanitize_display_name(
        display_name if display_name is not None else str(cfg_tel["display_name"])
    )
    effective_profile = html.escape(
        str(profile if profile is not None else cfg_tel["active_profile"]).strip()[:32] or "default",
        quote=True,
    )
    effective_kernel = str(kernel_backend if kernel_backend is not None else kernel_tel["backend"])
    effective_packs = (
        max(0, int(packs_count))
        if packs_count is not None
        else int(packs_tel["packs_discovered"])
    )
    hook_ceiling = int(cfg_tel["max_hook_chars"])

    widgets = build_telemetry_widgets(
        display_name=effective_brand,
        profile=effective_profile,
        kernel_backend=effective_kernel,
        packs_count=effective_packs,
        hook_ceiling_chars=hook_ceiling,
        live_telemetry=live,
    )
    return {
        "pack": PACK_NAME,
        "battery": BATTERY_NAME,
        "version": BATTERY_VERSION,
        "protocol": PACK_PROTOCOL,
        "status": "ok",
        "health": live["health"],
        "read_only": True,
        "title": f"{effective_brand} OS Telemetry Dashboard",
        "display_name": effective_brand,
        "profile": effective_profile,
        "kernel_backend": effective_kernel,
        "packs_count": effective_packs,
        "view_id": VIEW_ID,
        "route": VIEW_ROUTE,
        "endpoint": VIEW_ENDPOINT,
        "hook_ceiling_chars": hook_ceiling,
        "widget_count": len(widgets),
        "widgets": widgets,
        "telemetry": live,
    }


class OsDashboardBatteryPlugin:
    """HarnessPack v1.1 starter battery extending the OS Workbench and FastAPI router."""

    name = BATTERY_NAME
    version = BATTERY_VERSION
    tier = "battery"
    pack_protocol = PACK_PROTOCOL
    private_quarantined = False
    allow_public_release = True

    def __init__(
        self,
        *,
        display_name: str = "TQR",
        config_dir: Path | None = None,
        state_dir: Path | None = None,
    ) -> None:
        self.display_name = sanitize_display_name(display_name)
        self.config_dir = config_dir
        self.state_dir = state_dir

    def _tool_status(self, arguments: dict[str, Any]) -> dict[str, Any]:
        raw_brand = arguments.get("display_name")
        brand = str(raw_brand) if isinstance(raw_brand, str) and raw_brand.strip() else None
        raw_profile = arguments.get("profile")
        profile = str(raw_profile) if isinstance(raw_profile, str) and raw_profile.strip() else None
        raw_kernel = arguments.get("kernel_backend")
        kernel = str(raw_kernel) if isinstance(raw_kernel, str) and raw_kernel.strip() else None
        raw_count = arguments.get("packs_count")
        packs_count = (
            raw_count if isinstance(raw_count, int) and not isinstance(raw_count, bool) else None
        )
        return build_dashboard_status(
            display_name=brand,
            profile=profile,
            kernel_backend=kernel,
            packs_count=packs_count,
            config_dir=self.config_dir,
            state_dir=self.state_dir,
        )

    @hookimpl
    def register_workbench_assets(self) -> dict[str, Any]:
        """Enqueue OS 2027 design tokens CSS and studio ES6 module dynamically."""
        return {
            "pack": PACK_NAME,
            "stylesheets": [
                {"href": "/api/v1/packs/battery-os-dashboard/assets/os-tokens.css", "priority": 10},
            ],
            "module_scripts": [
                {"src": "/api/v1/packs/battery-os-dashboard/ui/os-studio.js", "priority": 10},
            ],
        }

    @hookimpl
    def register_workbench_views(self) -> list[dict[str, Any]]:
        """Register OS telemetry, Forge Conveyor v2.3, and Kanban views inside the Workbench shell."""
        return [
            {
                "id": VIEW_ID,
                "label": "OS Dashboard",
                "route": VIEW_ROUTE,
                "endpoint": VIEW_ENDPOINT,
                "pack": PACK_NAME,
                "description": (
                    "Read-only white-labeled OS telemetry aggregator reading XDG config, "
                    "generations/WAL, discovered packs, and kernel backend health."
                ),
            },
            {
                "id": "pack-os-conveyor-v23",
                "label": "Forge Conveyor v2.3",
                "route": "#view=pack-os-conveyor-v23",
                "endpoint": "/api/v1/packs/battery-os-dashboard/conveyor",
                "pack": PACK_NAME,
                "description": (
                    "Read-only telemetry overview for the 7-Stage Software Factory and "
                    "Forge Release Conveyor v2.3 gate pipeline."
                ),
            },
            {
                "id": "pack-os-kanban-board",
                "label": "OS Kanban & Work Orders",
                "route": "#view=pack-os-kanban-board",
                "endpoint": "/api/v1/packs/battery-os-dashboard/kanban",
                "pack": PACK_NAME,
                "description": (
                    "Read-only 7-stage Kanban work-order flow and 6-pod 156-agent "
                    "workforce capacity overview."
                ),
            },
        ]

    @hookimpl
    def register_fastapi_routers(self) -> list[tuple[str, Any]]:
        """Expose FastAPI telemetry endpoints mounted under /api/v1/packs/battery-os-dashboard."""
        try:
            from fastapi import APIRouter, Response
            from fastapi.responses import JSONResponse
        except ImportError:
            return []

        router = APIRouter()
        default_brand = self.display_name
        cfg_dir = self.config_dir
        st_dir = self.state_dir
        from .ecosystem_studio import (
            build_catalog_snapshot,
            build_ecosystem_snapshot,
            execute_mcp_tool_call,
            list_mcp_tools_snapshot,
            read_catalog_asset,
        )
        from .operations_panel import (
            ProcessRegistry,
            build_flows_summary,
            build_interactive_controls,
            build_kanban_summary,
            sanitize_control_text,
        )
        from .studio_js import get_os_studio_js

        proc_registry = ProcessRegistry()

        @router.get("/status", response_model=None)
        def dashboard_status(
            display_name: str | None = None,
            profile: str | None = None,
            packs_count: int | None = None,
        ) -> Any:
            res = build_dashboard_status(
                display_name=display_name if display_name is not None else default_brand,
                profile=profile,
                packs_count=packs_count,
                config_dir=cfg_dir,
                state_dir=st_dir,
            )
            kb = build_kanban_summary(proc_registry)
            res["kanban_lanes"] = kb["kanban_lanes"]
            res["actions"] = build_interactive_controls()
            res["processes_total"] = len(proc_registry.list_processes())
            return res

        @router.get("/processes", response_model=None)
        def dashboard_processes(status: str | None = None) -> Any:
            items = proc_registry.list_processes(status=status)
            return {
                "pack": PACK_NAME,
                "battery": BATTERY_NAME,
                "processes": items,
                "total": len(items),
                "actions": build_interactive_controls(),
            }

        @router.post("/processes", response_model=None)
        def register_dashboard_process(payload: dict[str, Any]) -> Any:
            entry = proc_registry.register_process(
                str(payload.get("process_id") or "proc-custom"),
                str(payload.get("name") or "Custom Process"),
                kind=str(payload.get("kind") or "conveyor"),
                stage=str(payload.get("stage") or "intake"),
                status=str(payload.get("status") or "running"),
                owner=str(payload.get("owner") or "operator"),
            )
            return {
                "pack": PACK_NAME,
                "status": "ok",
                "process": entry,
                "actions": build_interactive_controls(),
            }

        @router.get("/flows", response_model=None)
        def dashboard_flows() -> Any:
            summary = build_flows_summary(proc_registry)
            return {"pack": PACK_NAME, "battery": BATTERY_NAME, **summary}

        @router.post("/flows", response_model=None)
        def trigger_dashboard_flow(payload: dict[str, Any]) -> Any:
            proc_id = sanitize_control_text(str(payload.get("process_id") or "proc-factory-conveyor"), max_len=64)
            next_stage = payload.get("stage")
            next_status = payload.get("status")
            updated = proc_registry.update_process_state(
                proc_id,
                status=str(next_status) if next_status is not None else None,
                stage=str(next_stage) if next_stage is not None else None,
            )
            return {
                "pack": PACK_NAME,
                "status": "ok",
                "process": updated,
                "kanban_lanes": build_kanban_summary(proc_registry)["kanban_lanes"],
                "actions": build_interactive_controls(),
            }

        @router.get("/widgets")
        def dashboard_widgets(
            display_name: str | None = None,
            profile: str | None = None,
        ) -> dict[str, Any]:
            payload = build_dashboard_status(
                display_name=display_name if display_name is not None else default_brand,
                profile=profile,
                config_dir=cfg_dir,
                state_dir=st_dir,
            )
            widgets = payload["widgets"]
            return {
                "pack": PACK_NAME,
                "battery": BATTERY_NAME,
                "health": payload["health"],
                "widgets": widgets,
                "total": len(widgets),
            }

        @router.get("/telemetry")
        def dashboard_telemetry(display_name: str | None = None) -> dict[str, Any]:
            live = collect_live_os_telemetry(config_dir=cfg_dir, state_dir=st_dir)
            safe_brand = sanitize_display_name(
                display_name if display_name is not None else str(live["config"]["display_name"])
            )
            return {
                "pack": PACK_NAME,
                "battery": BATTERY_NAME,
                "service": f"{safe_brand} OS",
                "loopback_only": True,
                "read_only": True,
                "health": live["health"],
                "hook_ceiling_chars": int(live["config"]["max_hook_chars"]),
                "widgets_ready": 4,
                "telemetry": live,
            }

        @router.get("/conveyor")
        def dashboard_conveyor() -> dict[str, Any]:
            return {
                "pack": PACK_NAME,
                "battery": BATTERY_NAME,
                "conveyor_version": "2.3.0",
                "read_only": True,
                "loopback_only": True,
                "stages": list(FACTORY_STAGES),
                "stage_count": len(FACTORY_STAGES),
                "actions": [
                    "plan",
                    "init",
                    "prepare-bump",
                    "run-gates",
                    "commit-release",
                    "verify-rc",
                    "os-sync",
                    "scrub-history",
                    "publish-release",
                    "batch-publish",
                    "batch-status",
                    "batch-run",
                ],
                "bernstein_disjoint": True,
                "andon_quarantine_on_failure": True,
            }

        @router.get("/kanban", response_model=None)
        def dashboard_kanban() -> Any:
            kb = build_kanban_summary(proc_registry)
            return {
                "pack": PACK_NAME,
                "battery": BATTERY_NAME,
                "read_only": False,
                **kb,
            }

        @router.get("/workforce")
        def dashboard_workforce() -> dict[str, Any]:
            return {
                "pack": PACK_NAME,
                "battery": BATTERY_NAME,
                "read_only": True,
                "pods_total": 6,
                "agent_capacity_total": 156,
                "agents_per_pod": 26,
                "max_span_of_control": 7,
                "workforce_endpoint": "/api/v1/packs/battery-enterprise-hub/workforce",
            }

        @router.get("/ecosystem", response_model=None)
        def dashboard_ecosystem(request: Request) -> Any:
            return build_ecosystem_snapshot(request)

        @router.get("/catalog", response_model=None)
        def dashboard_catalog(
            request: Request,
            kind: str = "all",
            query: str = "",
        ) -> Any:
            return build_catalog_snapshot(request, kind=kind, query=query)

        @router.get("/asset", response_model=None)
        def dashboard_asset(
            request: Request,
            kind: str,
            asset_id: str | None = None,
            id: str | None = None,
            pack: str | None = None,
        ) -> Any:
            effective_id = asset_id if asset_id is not None and asset_id.strip() else (id or "")
            try:
                return read_catalog_asset(request, kind=kind, asset_id=effective_id, pack=pack)
            except ValueError as exc:
                return JSONResponse(status_code=400, content={"ok": False, "error": str(exc)})

        @router.get("/mcp-tools", response_model=None)
        def dashboard_mcp_tools(request: Request) -> Any:
            return list_mcp_tools_snapshot(request)

        @router.post("/mcp-call", response_model=None)
        async def dashboard_mcp_call(request: Request, payload: dict[str, Any]) -> Any:
            return await execute_mcp_tool_call(request, payload)

        @router.get("/assets/{asset_path:path}", response_model=None)
        def dashboard_static_asset(asset_path: str, request: Request) -> Any:
            status_code, body, media_type, headers = load_static_asset(asset_path)
            if status_code != 200:
                return Response(
                    content=body,
                    status_code=status_code,
                    media_type=media_type,
                    headers=headers,
                )
            if_none_match = (
                request.headers.get("if-none-match", "").strip()
                if request is not None and hasattr(request, "headers")
                else ""
            )
            if if_none_match and if_none_match == headers["ETag"]:
                return Response(status_code=304, headers=headers)
            return Response(
                content=body,
                status_code=200,
                media_type=media_type,
                headers=headers,
            )

        @router.get("/ui/os-studio.js", response_model=None)
        def dashboard_studio_js() -> Any:
            return Response(
                content=get_os_studio_js(),
                media_type="application/javascript; charset=utf-8",
                headers={
                    "Cache-Control": "no-cache",
                    "X-Content-Type-Options": "nosniff",
                },
            )

        return [(BATTERY_NAME, router)]

    @hookimpl
    def register_mcp_tools(self) -> list[dict[str, Any]]:
        """Expose battery_os_dashboard_status over JSON-RPC 2.0 MCP."""
        return [
            {
                "name": "battery_os_dashboard_status",
                "description": (
                    "Aggregate read-only live OS telemetry across XDG config, generations/WAL, "
                    "discovered packs, and kernel backend status."
                ),
                "source": PACK_NAME,
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "display_name": {"type": "string"},
                        "profile": {"type": "string"},
                        "kernel_backend": {"type": "string"},
                        "packs_count": {"type": "integer"},
                    },
                    "additionalProperties": False,
                },
                "handler": self._tool_status,
            }
        ]

    @hookimpl
    def register_skill_chains(self) -> list[dict[str, Any]]:
        """Expose 2 OS dashboard UI and telemetry skill chains (1 eloquence-gated, 1 internal)."""
        return [
            {
                "chain_id": "os-dashboard-release-brief-public",
                "pack": PACK_NAME,
                "modality": "usual",
                "skills": [
                    "battery-os-dashboard",
                    "visual-ui-review",
                    "modern-frontend",
                    "rostra-debate",
                    "eloquence-plain-language-ia",
                ],
                "terminal_skill": "eloquence-plain-language-ia",
                "eloquence_gate": True,
                "trigger_keywords": ["workbench", "ui-review", "dashboard"],
                "description": (
                    "Inspect OS workbench views empirically for accessibility and DOM safety "
                    "before publishing clear operator release notes."
                ),
            },
            {
                "chain_id": "os-dashboard-telemetry-internal",
                "pack": PACK_NAME,
                "modality": "usual",
                "skills": [
                    "battery-os-dashboard",
                    "observability-ontology",
                    "evidence-review",
                ],
                "terminal_skill": "evidence-review",
                "eloquence_gate": False,
                "trigger_keywords": ["os-status", "hook-budget", "telemetry"],
                "description": (
                    "Internal OS dashboard health polling verifying hook ceilings and "
                    "control-plane storage continuity."
                ),
            },
        ]

    @hookimpl
    def register_host_assets(self) -> dict[str, Any]:
        """Expose host skill and conditional rule files bounded under 8000 characters."""
        return {
            "pack": PACK_NAME,
            "tier": "battery",
            "protocol": PACK_PROTOCOL,
            "skills": ["skills/battery-os-dashboard/SKILL.md"],
            "rules": [
                "rules/battery-os-dashboard.md",
                "rules/modern-frontend-and-xss-hygiene.md",
            ],
            "agents": [],
            "workflows": [],
            "hooks": [],
            "max_hook_chars": MAX_HOOK_CHARS,
        }

    @hookimpl
    def register_factory_lines(self) -> list[dict[str, Any]]:
        """Register battery-os-dashboard Open Factory Spec production line metadata."""
        return [
            {
                "line_id": "battery-os-dashboard-line",
                "id": "battery-os-dashboard-line",
                "name": "battery-os-dashboard-line",
                "pack": PACK_NAME,
                "tier": "battery",
                "factory_spec": "factory.yaml",
                "ofs_version": "ofs/v1",
                "wire_protocol": PACK_PROTOCOL,
                "stages": list(FACTORY_STAGES),
                "archetype": "harness-battery-public",
                "private_quarantined": False,
                "allow_public_release": True,
            }
        ]

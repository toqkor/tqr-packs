"""Self-contained harness-pack/v1.1 plugin for pack scaffolding and conformance pre-checks."""

from __future__ import annotations

import re
from collections.abc import Callable, Mapping
from typing import TYPE_CHECKING, Any, TypeVar

_F = TypeVar("_F", bound=Callable[..., Any])
_HOOKIMPL_ATTR = "_harness_pack_v1_impl"

if TYPE_CHECKING:

    def hookimpl(function: _F) -> _F: ...
else:
    try:
        from tqr.sdk import hookimpl
    except ImportError:

        def hookimpl(function: _F) -> _F:
            setattr(function, _HOOKIMPL_ATTR, {})
            return function


BATTERY_NAME = "battery-genesis-sdk"
PACK_NAME = BATTERY_NAME
BATTERY_VERSION = "2.4.0"
PACK_PROTOCOL = "harness-pack/v1.1"
CANONICAL_PROTOCOLS: frozenset[str] = frozenset({"harness-pack/v1", "harness-pack/v1.1"})
MAX_HOOK_CHARS = 8000
FACTORY_STAGES: tuple[str, ...] = (
    "intake",
    "spec",
    "qloom-wave",
    "implement",
    "holdout-qa",
    "doc-publish",
    "release",
)
VALID_TIERS: frozenset[str] = frozenset({"battery", "public", "private"})
FORBIDDEN_MODULE_PREFIXES: tuple[str, ...] = ("harness_pack_", "tqr_pack_")
CORE_FORBIDDEN_PACK_PREFIXES: tuple[str, ...] = (
    "harness_pack_",
    "tqr_pack_",
    "tqr_battery_",
    "tqr_domain_",
    "tqr_private_",
)
_CORE_NAMESPACE_ROOTS: frozenset[str] = frozenset({"tqr", "tqr_core"})

_PACK_NAME_RE = re.compile(r"^[a-z][a-z0-9_-]{1,63}$")
_BRAND_SLUG_RE = re.compile(r"^[a-z][a-z0-9-]{1,23}$")
_PROTOCOL_RE = re.compile(r"^[a-z][a-z0-9-]+/v[0-9]+(?:\.[0-9]+)?$")
_ENTRY_MODULE_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_.]*(?::[A-Za-z_][A-Za-z0-9_]*)?$")
_CLASS_NAME_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")
_SLUG_SPLIT_RE = re.compile(r"[-_]+")


def _to_pascal_case(slug: str) -> str:
    parts = [part for part in _SLUG_SPLIT_RE.split(slug) if part]
    return "".join(part.capitalize() for part in parts) or "Pack"


def _validate_manifest_identity(
    raw: Mapping[str, Any],
    errors: list[str],
    warnings: list[str],
) -> None:
    name = raw.get("name")
    if not isinstance(name, str) or not _PACK_NAME_RE.fullmatch(name):
        errors.append(f"Invalid pack name {name!r}: expected ^[a-z][a-z0-9_-]{{1,63}}$.")

    version = raw.get("version")
    if not isinstance(version, str) or not version.strip() or len(version) > 64:
        errors.append("Manifest requires non-empty version string (<= 64 chars).")

    protocol = raw.get("pack_protocol") or raw.get("protocol")
    if not isinstance(protocol, str) or not _PROTOCOL_RE.fullmatch(protocol):
        errors.append(
            f"Invalid wire protocol {protocol!r}: expected pattern ^[a-z][a-z0-9-]+/v[0-9]+(?:\\.[0-9]+)?$."
        )
    elif protocol not in CANONICAL_PROTOCOLS:
        warnings.append(
            f"Protocol {protocol!r} differs from canonical {sorted(CANONICAL_PROTOCOLS)}; verify accepted_protocols."
        )


def _validate_manifest_tier_and_flags(
    raw: Mapping[str, Any],
    errors: list[str],
) -> Any:
    tier = raw.get("tier")
    if not isinstance(tier, str) or tier not in VALID_TIERS:
        errors.append(f"Invalid tier {tier!r}: expected one of {sorted(VALID_TIERS)}.")

    private_quarantined = raw.get("private_quarantined", tier == "private")
    allow_public_release = raw.get("allow_public_release", not bool(private_quarantined))
    if not isinstance(private_quarantined, bool):
        errors.append("private_quarantined must be a boolean.")
    if not isinstance(allow_public_release, bool):
        errors.append("allow_public_release must be a boolean.")
    if tier == "private" and allow_public_release is True:
        errors.append("Private tier packs must set allow_public_release = false.")
    if private_quarantined is True and allow_public_release is True:
        errors.append("private_quarantined = true conflicts with allow_public_release = true.")

    max_hook_chars = raw.get("max_hook_chars", MAX_HOOK_CHARS)
    if (
        isinstance(max_hook_chars, bool)
        or not isinstance(max_hook_chars, int)
        or max_hook_chars < 1
        or max_hook_chars > MAX_HOOK_CHARS
    ):
        errors.append(f"max_hook_chars must be an integer in 1..{MAX_HOOK_CHARS}.")
    return tier


def _validate_entry_module(
    entry_module: Any,
    tier: Any,
    errors: list[str],
    *,
    private_quarantined: bool | None = None,
) -> None:
    if entry_module is None:
        return
    if not isinstance(entry_module, str) or not _ENTRY_MODULE_RE.fullmatch(entry_module):
        errors.append(f"Invalid entry_module {entry_module!r}.")
        return
    mod_root = entry_module.split(":", 1)[0].split(".", 1)[0]
    if mod_root.startswith(FORBIDDEN_MODULE_PREFIXES):
        errors.append(
            f"CLEAN-002 violation: module prefix in {entry_module!r} must not start with {FORBIDDEN_MODULE_PREFIXES}."
        )
    elif mod_root in _CORE_NAMESPACE_ROOTS:
        errors.append(
            f"CLEAN-002 violation: pack entry_module {entry_module!r} must not squat inside core namespace {mod_root!r}."
        )
    elif tier == "private" and ("_domain_" in mod_root or "_battery_" in mod_root):
        errors.append(
            f"CLEAN-002 violation: private pack entry_module {entry_module!r} must use '<brand>_private_<pkg>' instead of domain/battery prefix."
        )
    elif tier == "battery":
        if private_quarantined is True:
            if "_private_" in mod_root and "_private_battery_" not in mod_root:
                errors.append(
                    f"CLEAN-002 violation: quarantined battery entry_module {entry_module!r} "
                    "must use '<brand>_private_battery_<topic>' or '<brand>_battery_<topic>'."
                )
        elif "_private_" in mod_root:
            errors.append(
                f"CLEAN-002 violation: {tier} pack entry_module {entry_module!r} must not reference a private quarantined module prefix."
            )
    elif tier == "public" and "_private_" in mod_root:
        errors.append(
            f"CLEAN-002 violation: {tier} pack entry_module {entry_module!r} must not reference a private quarantined module prefix."
        )


def check_manifest_conformance(manifest: Mapping[str, Any]) -> dict[str, Any]:
    """Validate a pack.toml dictionary against harness-pack/v1 and CLEAN-002 invariants."""
    nested = manifest.get("pack")
    raw: Mapping[str, Any] = nested if isinstance(nested, Mapping) else manifest
    errors: list[str] = []
    warnings: list[str] = []

    _validate_manifest_identity(raw, errors, warnings)
    tier = _validate_manifest_tier_and_flags(raw, errors)
    pq_raw = raw.get("private_quarantined", tier == "private")
    _validate_entry_module(
        raw.get("entry_module"),
        tier,
        errors,
        private_quarantined=pq_raw if isinstance(pq_raw, bool) else None,
    )

    plugin_class = raw.get("plugin_class")
    if plugin_class is not None and (
        not isinstance(plugin_class, str) or not _CLASS_NAME_RE.fullmatch(plugin_class)
    ):
        errors.append(f"Invalid plugin_class {plugin_class!r}.")

    description = raw.get("description", "")
    if not isinstance(description, str) or len(description) > 512:
        errors.append("description must be a string with length <= 512.")

    return {
        "valid": len(errors) == 0,
        "errors": errors,
        "warnings": warnings,
        "checked_fields": sorted(str(k) for k in raw),
    }


def scaffold_pack_preview(
    name: str,
    *,
    tier: str = "public",
    version: str = "1.0.0",
    description: str = "",
    brand_slug: str = "tqr",
    private_quarantined: bool | None = None,
) -> dict[str, Any]:
    """Generate a zero-mutation in-memory scaffold preview for a harness-pack/v1 repository."""
    cleaned_name = name.strip().lower()
    if not _PACK_NAME_RE.fullmatch(cleaned_name):
        raise ValueError(
            f"Invalid pack name {name!r}: expected ^[a-z][a-z0-9_-]{{1,63}}$."
        )
    cleaned_tier = tier.strip().lower()
    if cleaned_tier not in VALID_TIERS:
        raise ValueError(f"Invalid tier {tier!r}: expected one of {sorted(VALID_TIERS)}.")
    cleaned_brand = brand_slug.strip().lower()
    if not _BRAND_SLUG_RE.fullmatch(cleaned_brand):
        raise ValueError(
            f"Invalid brand_slug {brand_slug!r}: expected ^[a-z][a-z0-9-]{{1,23}}$."
        )
    cleaned_version = version.strip() or "1.0.0"

    resolved_private_quarantined = (
        cleaned_tier == "private" if private_quarantined is None else bool(private_quarantined)
    )
    if cleaned_tier == "private" and not resolved_private_quarantined:
        raise ValueError("Private tier packs must remain private_quarantined=True.")
    if cleaned_tier == "public" and resolved_private_quarantined:
        raise ValueError("Public tier packs cannot set private_quarantined=True; use tier='private' or tier='battery'.")

    topic = cleaned_name
    if cleaned_tier == "battery" and topic.startswith("battery-"):
        topic = topic[len("battery-") :]
    elif cleaned_tier == "private" and topic.startswith("private-"):
        topic = topic[len("private-") :]
    topic_slug = topic.replace("_", "-")
    topic_mod = topic.replace("-", "_")
    brand_mod = cleaned_brand.replace("-", "_")

    if cleaned_tier == "battery":
        if resolved_private_quarantined:
            dist_name = f"{cleaned_brand}-private-battery-{topic_slug}"
            module_pkg = f"{brand_mod}_private_battery_{topic_mod}"
            plugin_cls = f"{_to_pascal_case(topic_slug)}BatteryPlugin"
            archetype = "harness-battery-private-quarantined"
        else:
            dist_name = f"{cleaned_brand}-battery-{topic_slug}"
            module_pkg = f"{brand_mod}_battery_{topic_mod}"
            plugin_cls = f"{_to_pascal_case(topic_slug)}BatteryPlugin"
            archetype = "harness-battery-public"
    elif cleaned_tier == "private":
        dist_name = f"{cleaned_brand}-private-{topic_slug}"
        module_pkg = f"{brand_mod}_private_{topic_mod}"
        plugin_cls = f"{_to_pascal_case(topic_slug)}PrivatePlugin"
        archetype = "harness-pack-private-quarantined"
    else:
        dist_name = f"{cleaned_brand}-domain-{topic_slug}"
        module_pkg = f"{brand_mod}_domain_{topic_mod}"
        plugin_cls = f"{_to_pascal_case(topic_slug)}DomainPlugin"
        archetype = "harness-pack-public"

    allow_public_release = not resolved_private_quarantined
    desc = (
        description.strip()
        or f"Clean-genesis {cleaned_tier} harness-pack/v1 extension for {cleaned_name}."
    )
    entry_module = f"{module_pkg}.plugin:{plugin_cls}"

    manifest_dict: dict[str, Any] = {
        "pack_protocol": PACK_PROTOCOL,
        "name": cleaned_name,
        "version": cleaned_version,
        "tier": cleaned_tier,
        "core_api_range": ">=2.0.0,<3.0.0",
        "entry_module": entry_module,
        "plugin_class": plugin_cls,
        "private_quarantined": resolved_private_quarantined,
        "allow_public_release": allow_public_release,
        "max_hook_chars": MAX_HOOK_CHARS,
        "factory_spec": "factory.yaml",
        "ccm_router": "ccm/README.md",
        "skills_dir": "skills",
        "rules_dir": "rules",
        "description": desc,
    }

    pack_toml = "\n".join(
        [
            f'pack_protocol = "{PACK_PROTOCOL}"',
            f'name = "{cleaned_name}"',
            f'version = "{cleaned_version}"',
            f'tier = "{cleaned_tier}"',
            'core_api_range = ">=2.0.0,<3.0.0"',
            f'entry_module = "{entry_module}"',
            f'plugin_class = "{plugin_cls}"',
            f"private_quarantined = {'true' if resolved_private_quarantined else 'false'}",
            f"allow_public_release = {'true' if allow_public_release else 'false'}",
            f"max_hook_chars = {MAX_HOOK_CHARS}",
            'factory_spec = "factory.yaml"',
            'ccm_router = "ccm/README.md"',
            'skills_dir = "skills"',
            'rules_dir = "rules"',
            f'description = "{desc}"',
            "",
        ]
    )

    pyproject_lines = [
        "[build-system]",
        'requires = ["setuptools>=77.0.0"]',
        'build-backend = "setuptools.build_meta"',
        "",
        "[project]",
        f'name = "{dist_name}"',
        f'version = "{cleaned_version}"',
        f'description = "{desc}"',
    ]
    if resolved_private_quarantined:
        pyproject_lines.extend(
            [
                'license = "LicenseRef-TQR-Private-Quarantine"',
                'classifiers = ["Private :: Do Not Upload"]',
            ]
        )
    else:
        pyproject_lines.append('license = "MIT"')
    pyproject_lines.extend(
        [
            'requires-python = ">=3.11"',
            "dependencies = []",
            "",
            '[project.entry-points."harness.packs.v1"]',
            f'"{cleaned_name}" = "{entry_module}"',
            "",
        ]
    )
    pyproject_toml = "\n".join(pyproject_lines)

    factory_yaml = "\n".join(
        [
            "apiVersion: ofs/v1",
            "kind: SoftwareFactory",
            "metadata:",
            f"  name: {cleaned_name}",
            "  mode: single",
            f"  archetype: {archetype}",
            f"  private_quarantined: {'true' if resolved_private_quarantined else 'false'}",
            f"  allow_public_release: {'true' if allow_public_release else 'false'}",
            f"  wire_protocol: {PACK_PROTOCOL}",
            "  repos:",
            f"    - {cleaned_name}",
            "",
        ]
    )

    conformance = check_manifest_conformance(manifest_dict)
    return {
        "battery": BATTERY_NAME,
        "version": BATTERY_VERSION,
        "dry_run": True,
        "mutated_disk": False,
        "pack_name": cleaned_name,
        "dist_name": dist_name,
        "module_package": module_pkg,
        "plugin_class": plugin_cls,
        "entry_module": entry_module,
        "tier": cleaned_tier,
        "archetype": archetype,
        "private_quarantined": resolved_private_quarantined,
        "allow_public_release": allow_public_release,
        "conformance": conformance,
        "files": {
            "pack.toml": pack_toml,
            "pyproject.toml": pyproject_toml,
            "factory.yaml": factory_yaml,
        },
    }


class GenesisSdkBatteryPlugin:
    """HarnessPack v1.1 starter battery for pack scaffolding and conformance pre-checks."""

    name = BATTERY_NAME
    version = BATTERY_VERSION
    tier = "battery"
    pack_protocol = PACK_PROTOCOL
    private_quarantined = False
    allow_public_release = True

    def _tool_scaffold_preview(self, arguments: dict[str, Any]) -> dict[str, Any]:
        if isinstance(arguments.get("manifest"), Mapping):
            return {
                "battery": BATTERY_NAME,
                "mode": "conformance_only",
                "conformance": check_manifest_conformance(arguments["manifest"]),
            }

        raw_name = str(arguments.get("name") or "sample-pack")
        raw_tier = str(arguments.get("tier") or "public")
        raw_version = str(arguments.get("version") or "1.0.0")
        raw_desc = str(arguments.get("description") or "")
        raw_brand = str(arguments.get("brand_slug") or "tqr")
        raw_pq = arguments.get("private_quarantined")
        if raw_pq is not None and not isinstance(raw_pq, bool):
            raise ValueError("private_quarantined must be a boolean when provided.")
        return scaffold_pack_preview(
            raw_name,
            tier=raw_tier,
            version=raw_version,
            description=raw_desc,
            brand_slug=raw_brand,
            private_quarantined=raw_pq,
        )

    @hookimpl
    def register_mcp_tools(self) -> list[dict[str, Any]]:
        """Expose battery_genesis_scaffold_preview over JSON-RPC 2.0 MCP."""
        return [
            {
                "name": "battery_genesis_scaffold_preview",
                "description": (
                    "Preview a zero-mutation harness-pack/v1 pack scaffold or pre-check "
                    "a pack.toml manifest dictionary for clean-room conformance."
                ),
                "source": BATTERY_NAME,
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "name": {"type": "string"},
                        "tier": {"type": "string"},
                        "version": {"type": "string"},
                        "description": {"type": "string"},
                        "brand_slug": {"type": "string"},
                        "private_quarantined": {"type": "boolean"},
                        "manifest": {"type": "object"},
                    },
                    "additionalProperties": False,
                },
                "handler": self._tool_scaffold_preview,
            }
        ]

    @hookimpl
    def register_skill_chains(self) -> list[dict[str, Any]]:
        """Expose 2 Genesis SDK pack onboarding and genome conformance skill chains."""
        return [
            {
                "chain_id": "genesis-pack-onboarding-public",
                "pack": PACK_NAME,
                "modality": "universal",
                "skills": [
                    "battery-genesis-sdk",
                    "context-cascade-architect",
                    "open-knowledge-format",
                    "rostra-debate",
                    "eloquence-academic-editorial",
                ],
                "terminal_skill": "eloquence-academic-editorial",
                "eloquence_gate": True,
                "trigger_keywords": ["pack-scaffold", "onboarding", "genesis-spec"],
                "description": (
                    "Scaffold and document a new harness-pack/v1.1 extension with progressive "
                    "disclosure routers and editorial clarity."
                ),
            },
            {
                "chain_id": "genesis-genome-conformance-internal",
                "pack": PACK_NAME,
                "modality": "universal",
                "skills": [
                    "battery-genesis-sdk",
                    "semver-gate",
                    "validating-json-data",
                ],
                "terminal_skill": "validating-json-data",
                "eloquence_gate": False,
                "trigger_keywords": ["genome", "conformance", "pack-manifest"],
                "description": (
                    "Internal pack genome compilation and manifest schema conformance check."
                ),
            },
        ]

    @hookimpl
    def register_host_assets(self) -> dict[str, Any]:
        """Expose host skill and conditional rule assets bounded under 8000 characters."""
        return {
            "pack": PACK_NAME,
            "tier": "battery",
            "protocol": PACK_PROTOCOL,
            "skills": ["skills/battery-genesis-sdk/SKILL.md"],
            "rules": [
                "rules/battery-genesis-sdk.md",
                "rules/cascade-context-and-progressive-disclosure.md",
                "rules/semver-and-protocol-compatibility.md",
            ],
            "agents": [],
            "workflows": [],
            "hooks": [],
            "max_hook_chars": MAX_HOOK_CHARS,
        }

    @hookimpl
    def register_factory_lines(self) -> list[dict[str, Any]]:
        """Register battery-genesis-sdk Open Factory Spec production line metadata."""
        return [
            {
                "line_id": "battery-genesis-sdk-line",
                "id": "battery-genesis-sdk-line",
                "name": "battery-genesis-sdk-line",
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

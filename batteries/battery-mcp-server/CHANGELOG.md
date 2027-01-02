# Changelog

This file tracks human-facing releases for `battery-mcp-server` starting from the clean-genesis `2.0.0` baseline.

## [2.6.0] - 2027-01-02

### Added

* **Scoped Session Compatibility Documentation (`README.md`):** Documented `TQR_SESSION_SCOPE` (`<ENV_PREFIX>_SESSION_SCOPE`) fail-open JSON session scoping for MCP toolpack and resource exposure.

### Changed

* **v2.6.0 Release Alignment:** Bumped pack metadata, plugin `BATTERY_VERSION`, and version tests to `2.6.0`.

## [2.5.0] - 2026-12-28

### Added

* **Virtual MCP Filesystem Projection & Extension Validator (`fs_and_extensions.py`):** Added `project_mcp_filesystem()` (read-only virtual projection of `search`, `tools/`, `resources/`, and SHA-256-verified `skills/` with mount node/catalog/help caps and write-timeout idempotency warnings) and `validate_mcp_extensions()` (capabilities negotiation, mandatory `ifMatchEtag` optimistic concurrency on writes, and safe `ui://`/`tqr://` `_meta.ui.resourceUri` validation), wired into `battery_mcp_diagnose`.

### Changed

* **Core Reserved Namespace & JSON-RPC Parity (`plugin.py`):** Updated `CORE_RESERVED_TOOLS` to cover all `20` immutable core MCP tools and expanded `SUPPORTED_JSONRPC_METHODS`.

## [2.0.0] - 2026-12-24

Initial clean-genesis release of the Tier-2 `battery-mcp-server` starter battery.

### Added

* **Tool-Schema Validator (`validate_tool_schema`):** Validates lowercase tool names, concise descriptions, `object` input schemas, property type declarations, and `required` key integrity.
* **Namespace Collision Checker (`check_namespace_collisions`):** Flags external pack tools that shadow any of the eight core MCP tools or duplicate another pack tool name.
* **JSON-RPC 2.0 Envelope Diagnostics (`diagnose_jsonrpc_envelope`):** Validates `jsonrpc: "2.0"`, supported MCP protocol methods, and `tools/call` argument structure without executing handlers.
* **HarnessPack Plugin (`McpServerBatteryPlugin`):** Registers `battery_mcp_diagnose`, one Gate-0 rule (`MCP_NO_UNSAFE_EVAL_DIRECTIVE`), and `<= 8000`-character host skill and rule assets.
* **Factory Manifest and Genome:** Added `pack.toml`, `factory.yaml`, `examples/01_minimal_fixture.py`, `tests/test_battery.py`, and federated Pack-Genesis metadata.

## [2.4.0] - 2026-12-27

### Fixed

* Added recursive `items` schema validation to `validate_tool_schema()` and declared `"items": {"type": "object"}` on `battery_mcp_diagnose` array properties for strict FunctionDeclaration compliance.

## [2.3.0] - 2026-12-26

### Changed

- Synchronized pack version, `genesis/` blueprints, and publish receipt with `tqr-core v2.3.0`.


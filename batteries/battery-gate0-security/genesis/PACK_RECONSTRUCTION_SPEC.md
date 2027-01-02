# Federated Pack Reconstruction Spec: battery-gate0-security

Generated deterministically by `tqr-genesis-compile --compile-pack`.
This bundle lives exclusively inside the pack repository so the public
zero-domain `tqr-genesis` core genome remains permanently domain-free.

## Pack Manifest Contract

- **Name:** `battery-gate0-security`
- **Version:** `2.6.0`
- **Tier:** `battery`
- **Wire Protocol:** `harness-pack/v1.1`
- **Core API Range:** `>=2.0.0,<3.0.0`
- **Entry Module:** `tqr_battery_gate0_security.plugin:BatteryGate0SecurityPlugin`
- **Private Quarantined:** `false`
- **Allow Public Release:** `true`
- **Max Hook Output Chars:** `8000`

## Implemented `HarnessPackSpec` Hooks

- `register_cli_commands`
- `register_factory_lines`
- `register_fastapi_routers`
- `register_gate0_rules`
- `register_host_assets`
- `register_mcp_tools`
- `register_skill_chains`

## Python Module AST Inventory

- `src/tqr_battery_gate0_security/__init__.py` (`tqr_battery_gate0_security`): classes=[none], functions=[none]
- `src/tqr_battery_gate0_security/did_scanner.py` (`tqr_battery_gate0_security.did_scanner`): classes=[InvariantSpec, SecurityFinding, DefenseInDepthScanner], functions=[redact_sensitive_text, check_gate_0_secrets, enforce_hook_budget, register_security_profile, get_valid_profiles, detect_project_profile, load_secgate_ignores, discover_scan_targets, scan_pqc_advisory_text]
- `src/tqr_battery_gate0_security/nasa_power_of_ten.py` (`tqr_battery_gate0_security.nasa_power_of_ten`): classes=[none], functions=[audit_nasa_power_of_ten]
- `src/tqr_battery_gate0_security/owasp_asi.py` (`tqr_battery_gate0_security.owasp_asi`): classes=[CommonVulnerabilitySpec, OwaspAsiControl], functions=[audit_owasp_asi]
- `src/tqr_battery_gate0_security/plugin.py` (`tqr_battery_gate0_security.plugin`): classes=[BatteryGate0SecurityPlugin], functions=[get_gate0_regex_rules, check_hook_budget, audit_python_ast, audit_text_and_ast]
- `src/tqr_battery_gate0_security/threat_and_execpolicy.py` (`tqr_battery_gate0_security.threat_and_execpolicy`): classes=[none], functions=[parse_component_security_md, evaluate_two_plane_execpolicy, classify_security_finding_validation, verify_live_deny_path_contract]

## Declared Pack Assets

- **Skills:** 59
- **Rules:** 4
- **Workflows:** 0
- **Docs:** 1

## Clean-Room Verification Checklist

1. Validate `pack.toml` against `tqr-genesis/schemas/pack_manifest.schema.json`.
2. Confirm every emitted hook stays at or below `8000` characters.
3. Mount this pack dynamically into `tqr-core`'s `PackRegistry` with zero core edits.
4. Verify `allow_public_release` matches the pack tier policy before release.

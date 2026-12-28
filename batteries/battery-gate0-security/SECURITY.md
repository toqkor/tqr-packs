# Security Model: `battery-gate0-security`

## Trust Boundaries
- Untrusted agent prompts, third-party Markdown skills, and external diffs enter through read-only inspection APIs before execution.
- Local developer workspace files remain isolated from host configuration (`~/.gemini/antigravity-cli/`, `~/.config/tqr/secrets/`) and read-only corpus vaults.
- Subprocess invocations cross from Python control plane into OS execution and must pass both sandbox mode checks and two-plane execpolicy prefix rules.

## Protected Assets
- Local credentials and API tokens stored strictly under `0600` XDG `secrets/` directories.
- Integrity of public repository `PUBLISH_ALLOWLIST.toml`, `PUBLISH_RECEIPT.json`, and `PACK_RECONSTRUCTION_SPEC.md`.
- Lifecycle hook payload budgets (`<= 8000` characters) and deterministic Gate-0 pre-flight rules.

## Entrypoints
- `battery_gate0_audit` and `sec_did_audit` MCP JSON-RPC tools.
- `tqr sec-did-audit` CLI subcommand and optional `/api/v1/packs/battery-gate0-security/*` FastAPI routes.
- `register_gate0_rules()` pluggy hook invoked by `tqr-core`.

## Forbidden Actions
- Never invoke shell-mode subprocess execution (`shell=True`) or dynamic code evaluation (`eval`/`exec`/`pickle.loads`).
- Never emit unverified security alerts as confirmed exploits without sandbox PoC reproduction.
- Never allow a permissive `allow` rule to override a matching `forbidden` or `prompt` execpolicy rule.
- Never mutate protected host configuration files or leak raw secrets into logs, receipts, or public Markdown.

## Validation Rules
- Every component `SECURITY.md` must declare all five canonical sections with non-empty entries.
- Two-plane execpolicy evaluates `forbidden > prompt > allow` precedence alongside sandbox mode enforcement.
- Live deny-path probes must confirm fail-closed rejection with non-empty error codes and zero secret leakage.

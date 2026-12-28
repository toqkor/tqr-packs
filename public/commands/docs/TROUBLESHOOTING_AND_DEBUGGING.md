# Troubleshooting and Debugging

Resolve unexpected Gate-0 quarantine blocks, prefix-matchability warnings, and atlas lookup gaps with these symptom-first checks.

## Symptom 1: `PreToolUse` Hook Denies a Shell Command

- **Cause:** One of the 17 quarantine rules (`CMD_Q01`..`CMD_Q17`) matched a hazardous pattern inside the tool payload.
- **Diagnostic:** Call `commands_quarantine_check` with the exact command string and inspect `matches[].rule_id` and `suggested_alternatives`.
- **Fix:** Replace the flagged invocation with the recommended script file, list-based subprocess call, or read-only Git/atlas recipe.

## Symptom 2: `check_prefix_matchable()` Reports `prefix_matchable: false`

- **Cause:** The command includes shell chaining (`&&`, `;`, `|`), variable expansions, command substitutions, or a wrapper binary (`env`, `sudo`, `xargs`).
- **Diagnostic:** Inspect the returned `hazards` list.
- **Fix:** Split chained commands into separate single-binary steps using literal paths and arguments.

## Symptom 3: `tqr-hook` Reports `dynamic_rules_count: 0`

- **Cause:** `PackRegistry.discover()` did not scan the directory containing `commands/pack.toml`.
- **Diagnostic:** Run `tqr pack list --json` and inspect `paths.packs_search_paths` via `tqr config get paths.packs_search_paths --json`.
- **Fix:** Add `~/src/tqr/tqr-packs/public` to `paths.packs_search_paths` inside `~/.config/tqr/config.toml` and verify `GET /api/v1/control-plane/hooks` lists `>= 17` dynamic rules.

## Symptom 4: `commands_advise` Returns an Empty List

- **Cause:** The combination of `query` tokens and `category` filter matched no atlas recipe.
- **Diagnostic:** Call `advise_commands("")` or `GET /api/v1/packs/commands/atlas` without filters to inspect all categories.
- **Fix:** Broaden the query terms or drop the restrictive `category` parameter.

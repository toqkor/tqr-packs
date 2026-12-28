# Troubleshooting and Debugging

Resolve CLI mounting failures, syntax parse errors, and refactoring gate rejections with these symptom-first fixes.

## Symptom 1: `tqr cs-lexicon` Reports Unknown Command

- **Cause:** `PackRegistry.discover()` did not scan the `public/` pack directory containing `coding/pack.toml`.
- **Diagnostic:** Run `tqr pack list --json` and inspect `paths.packs_search_paths` via `tqr config get paths.packs_search_paths --json`.
- **Fix:** Add `~/src/tqr/tqr-packs/public` to `paths.packs_search_paths` in `~/.config/tqr/config.toml` (or run `tqr pack link`), then re-run `tqr cs-lexicon list --json`.

## Symptom 2: `analyze_python_source()` Returns `valid_syntax: false`

- **Cause:** Input code contains invalid Python syntax or unclosed indentation blocks.
- **Diagnostic:** Inspect the `error` field (`SyntaxError at line N: ...`) in the diagnostic payload.
- **Fix:** Correct the syntax error in the source file and re-run `coding_ast_metrics`.

## Symptom 3: `check_refactoring_safety()` Reports `safe: false`

- **Cause:** The edited source dropped a public function, reordered or renamed public parameters, or increased peak cyclomatic complexity.
- **Diagnostic:** Inspect `removed_symbols`, `signature_changes`, and `complexity_delta`.
- **Fix:** Restore public parameter signatures (or add a deprecation adapter) and simplify nested conditionals until `complexity_delta <= 0`.

## Symptom 4: `cs-lexicon lookup` Exits `1`

- **Cause:** No lexicon term or alias matched the supplied query string.
- **Diagnostic:** Run `tqr cs-lexicon list --json` to view every registered canonical term and alias.
- **Fix:** Query one of the listed terms or filter by `--category`.

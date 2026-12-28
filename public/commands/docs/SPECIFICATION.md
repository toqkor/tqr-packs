# Normative Specification

This specification defines the 17 Gate-0 shell quarantine rules, prefix-matchability hazards, curated atlas schema, and `harness-pack/v1` hooks for `tqr-domain-commands`.

## 1. 17-Pattern Unsafe Shell Quarantine Catalog

`register_gate0_rules()` returns 17 linear-time regex dictionaries (`{"rule_id", "pattern", "message", "severity"}`):

| # | Rule ID | Severity | Hazard Guarded |
| :-: | :--- | :--- | :--- |
| 1 | `CMD_Q01_BARE_SYSTEM_PYTHON` | `MEDIUM` | Bare `/usr/bin/python` bypassing active virtual environment |
| 2 | `CMD_Q02_INLINE_PYTHON_MULTILINE` | `HIGH` | Multiline or compound inline `python -c` invocations |
| 3 | `CMD_Q03_SUBPROCESS_SHELL_MODE` | `CRITICAL` | Subprocess shell execution mode enabling CWE-78 injection |
| 4 | `CMD_Q04_OS_SHELL_EXEC` | `CRITICAL` | Raw OS shell execution function bypassing argument lists |
| 5 | `CMD_Q05_REMOTE_CURL_PIPE_SH` | `CRITICAL` | Piping remote `curl` or `wget` payloads into a shell |
| 6 | `CMD_Q06_DESTRUCTIVE_RM_RF` | `CRITICAL` | Recursive force delete on root, home, or wildcard targets |
| 7 | `CMD_Q07_DESTRUCTIVE_GIT_RESET` | `HIGH` | Destructive `git reset --hard`, `git clean -f`, or force push |
| 8 | `CMD_Q08_REMOTE_PRIVILEGED_MUTATION` | `CRITICAL` | Remote `ssh ... sudo` or privileged daemon mutation |
| 9 | `CMD_Q09_WORLD_WRITABLE_CHMOD` | `HIGH` | World-writable `chmod 777` or `a+rwx` permissions (CWE-732) |
| 10 | `CMD_Q10_INSECURE_TLS_BYPASS` | `HIGH` | Disabling TLS certificate validation via `-k` or insecure flags |
| 11 | `CMD_Q11_UNBOUNDED_SHELL_POLLING` | `MEDIUM` | Long `sleep` delays or infinite shell polling loops |
| 12 | `CMD_Q12_HEREDOC_SHELL_INJECTION` | `MEDIUM` | Brittle stdin `EOF` heredoc script injection |
| 13 | `CMD_Q13_CROSS_OS_MOUNT_ARCHIVE` | `MEDIUM` | Active databases or archives targeting cross-OS mounts |
| 14 | `CMD_Q14_UNPINNED_SYSTEM_PIP` | `HIGH` | Mutating system site-packages or weakening pip TLS trust |
| 15 | `CMD_Q15_RAW_OFFICE_ZIP_MUTATION` | `MEDIUM` | Raw zip XML archive edits on `.docx` files |
| 16 | `CMD_Q16_DYNAMIC_CODE_EVAL` | `HIGH` | Dynamic string code evaluation on untrusted input (CWE-94) |
| 17 | `CMD_Q17_UNBOUNDED_LOG_HOOK_DUMP` | `MEDIUM` | Dumping unbounded `.log`/`.jsonl` files into hook output |

## 2. Prefix-Matchable Command Contract

`check_prefix_matchable(command)` marks a command `prefix_matchable: true` only when all six hazards stay absent:

1. `COMMAND_SUBSTITUTION` (backticks or subshell expansion)
2. `VARIABLE_EXPANSION` (shell `$VAR` or braced variable expansion)
3. `SHELL_CHAIN_OR_PIPE` (`&&`, `||`, `;`, or `|`)
4. `BRACE_EXPANSION` (`{a,b}`)
5. `SHELL_BACKGROUNDING` (trailing or standalone `&`)
6. `WRAPPER_BINARY:<name>` (`env`, `sudo`, `timeout`, `xargs`, or `eval`)

## 3. `HarnessPackSpec` Hook Contracts

`CommandsPackPlugin` implements eight `@hookimpl` hooks:

- `register_gate0_rules()` -> 17 regex rule dictionaries
- `register_mcp_tools()` -> `[commands_advise, commands_quarantine_check]`
- `register_fastapi_routers()` -> `[("commands", router)]` exposing `GET /status` and `GET /atlas`
- `register_workbench_views()` -> `id = "pack-commands"`, `route = "#view=pack-commands"`, `endpoint = "/api/v1/packs/commands/status"`
- `register_palace_wings()` -> `id = "commands"`, `tunnels = ["coding", "software_factory"]`
- `register_host_assets()`, `register_factory_lines()`, and `register_workflows()`

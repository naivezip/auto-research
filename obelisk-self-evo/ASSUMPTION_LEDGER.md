# TraceGate Assumption Ledger (M0 / M1 Implementation)

Every under-determined implementation parameter is explicitly declared here before code depends on it:

1. **Obelisk Schema Alignment**:
   - Reads directly from Obelisk's canonical SQLite tables: `sessions`, `messages`, `tool_calls`, `tool_results` (filtering `COALESCE(m.visibility, 'visible') = 'visible'`).
   - Failures are identified by `tool_results.is_error = 1` OR non-zero exit code / traceback markers in shell tool results when a provider does not set `is_error`.
   - TraceGate persists its own auxiliary tables (`tracegate_records`, `tracegate_episodes`) in a separate SQLite file (`tracegate.sqlite` by default) so it never contends with Obelisk's daemon writer lease on `~/.obelisk/obelisk.sqlite`.
2. **Command Family Normalization (`cmd_family`)**:
   - Strips leading env vars (`FOO=bar`), `cd ... &&`, and volatile flags (`-v`, `-vv`, `-q`, `--tb=...`, `-k ...`), keeping `<runner> <subcommand>` (e.g., `pytest`, `python -m pytest`, `npm test`, `cargo test`, `go test`, `ruff check`, `mypy`).
3. **Error Class Normalization (`error_class`)**:
   - Extracts canonical exception/linter token via deterministic regex (Python `*Error`/`*Exception`, `AssertionError`, `SyntaxError`, `ModuleNotFoundError`, Rust `E\d{4}`, TypeScript `TS\d{4}`, ESLint/Ruff rule codes, or `EXIT_<code>` fallback).
4. **Target Scope (`target_scope`)**:
   - Defaults to parent directory / package prefix of the primary failing file (e.g. `src/auth`), falling back to `sessions.project` when no file path appears in the error trace.
5. **Token Budgeting (`<= 600 tokens`)**:
   - Deterministic character-to-token proxy (`1 token ~= 4 chars`) enforcing strict per-slot caps: `trigger <= 150t` (600 chars), `diagnostic_probes <= 150t` (600 chars), `net_edit_diff <= 250t` (1000 chars), `verification_cmd <= 50t` (200 chars).
6. **Diagnostic Probe Filter ($m=3$)**:
   - Read-only tools (`Read`, `View`, `Grep`, `Glob`, or read-only `Bash` commands like `cat`, `head`, `tail`, `sed -n`, `rg`, `git show`, `git diff`, `python -c` inspect) targeting at least one path in `witness_files` or `target_scope`, taking the last 3 before the winning edit.
7. **Revocation Policy ($k=2$ Distinct Episodes)**:
   - Tracked per `(record_id, episode_id)`. Only the **first re-run of `cmd_family` after >= 1 workspace edit** in an episode is evaluated; max 1 disconfirmation per episode; revoked (`active = 0`) when distinct disconfirming episodes reach `k = 2`.
8. **M1 Pilot Runner**:
   - Supports zero-cost local Ollama (`--backend ollama --model qwen2.5-coder:7b`) and OpenAI-compatible APIs (`--backend openai --base-url ... --model ...`). Does not fabricate benchmark results; executes against real task JSONL files provided by the user.

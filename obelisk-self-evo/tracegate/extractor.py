"""Deterministic zero-LLM extractor for TraceGate predicates and net-recovery spans."""

from __future__ import annotations

import hashlib
import posixpath
import re
import shlex
from typing import Iterable

from .models import Predicate, RecoverySpan, ToolEvent, TraceGateRecord

# Per Assumption Ledger: 1 token ~= 4 chars; total span strictly capped at 600 tokens (2400 chars).
MAX_TRIGGER_CHARS = 600       # <= 150 tokens
MAX_PROBES_CHARS = 600        # <= 150 tokens
MAX_DIFF_CHARS = 1000         # <= 250 tokens
MAX_VERIFY_CHARS = 200        # <= 50 tokens
MAX_DIAGNOSTIC_PROBES = 3

SHELL_TOOLS = {"Bash", "bash", "Shell", "shell", "Terminal", "run_command", "execute_bash"}
EDIT_TOOLS = {"Edit", "Write", "MultiEdit", "Patch", "apply_patch", "write_to_file", "replace_file_content"}
READ_TOOLS = {"Read", "View", "view_file", "Grep", "Glob", "grep_search", "find_by_name"}

READ_ONLY_BASH_PREFIXES = (
    "cat ", "head ", "tail ", "sed -n", "rg ", "grep ", "git show", "git diff", "git log", "nl ",
)

ERROR_PATTERNS = [
    re.compile(r"\b([A-Z][A-Za-z0-9]+(?:Error|Exception|Warning))\b"),
    re.compile(r"\b(TS\d{4})\b"),
    re.compile(r"\b(E\d{4})\b"),
    re.compile(r"\b([A-Z]\d{3,4})\b"),
    re.compile(r"exit(?:ed with)?\s+code\s+(\d+)", re.IGNORECASE),
]

FILE_PATH_PATTERN = re.compile(
    r"(?:File\s+\"|(?<![\w/.-]))((?:[\w.-]+/)+[\w.-]+\.(?:py|ts|tsx|js|jsx|go|rs|java|c|cpp|h|toml|yaml|yml|json))\b"
)


def _truncate(text: str, max_chars: int) -> str:
    text = text.strip()
    if len(text) <= max_chars:
        return text
    return text[: max_chars - 3].rstrip() + "..."


def _normalize_rel_path(path: str) -> str:
    p = path.replace("\\", "/").strip().strip("\"'")
    p = re.sub(r"^\./+", "", p)
    return posixpath.normpath(p) if p else ""


def extract_command_text(event: ToolEvent) -> str:
    """Extract shell command text from heterogeneous provider input_json shapes."""
    for key in ("command", "cmd", "script"):
        val = event.input_data.get(key)
        if isinstance(val, str) and val.strip():
            return val.strip()
    return ""


def normalize_cmd_family(command: str) -> str:
    """Normalize a shell/test/build command to its canonical runner family."""
    cmd = command.strip()
    if not cmd:
        return ""
    # Drop leading `cd ... &&` chains
    if "&&" in cmd:
        parts = [p.strip() for p in cmd.split("&&") if p.strip()]
        cmd = parts[-1]
    try:
        tokens = shlex.split(cmd)
    except ValueError:
        tokens = cmd.split()
    # Strip leading KEY=VAL env assignments
    while tokens and "=" in tokens[0] and not tokens[0].startswith("-"):
        tokens.pop(0)
    if not tokens:
        return ""

    head = posixpath.basename(tokens[0])
    # Handle `python -m <module>` or `uv run <tool>` or `npx <tool>`
    if head in {"python", "python3"} and len(tokens) >= 3 and tokens[1] == "-m":
        return f"python -m {tokens[2]}"
    if head in {"uv", "poetry", "npx", "pnpm", "npm", "yarn", "cargo", "go", "ruff", "git"} and len(tokens) >= 2:
        sub = tokens[1]
        if sub == "run" and len(tokens) >= 3:
            return f"{head} run {tokens[2]}"
        if not sub.startswith("-"):
            return f"{head} {sub}"
    return head


def normalize_error_class(output: str) -> str:
    """Extract canonical exception / compiler / linter error class from tool output."""
    if not output:
        return "UNKNOWN_ERROR"
    for pat in ERROR_PATTERNS:
        matches = pat.findall(output)
        if matches:
            # Prefer the last exception in a traceback (root error line)
            last = matches[-1]
            return f"EXIT_{last}" if last.isdigit() else last
    if "FAILED" in output:
        return "TEST_FAILED"
    return "UNKNOWN_ERROR"


def extract_error_files(output: str) -> list[str]:
    """Extract referenced repository file paths from stderr/traceback output."""
    seen: list[str] = []
    for m in FILE_PATH_PATTERN.findall(output or ""):
        norm = _normalize_rel_path(m)
        if norm and not norm.startswith(("usr/", "lib/", "opt/", "tmp/", "/")) and norm not in seen:
            seen.append(norm)
    return seen


def _is_shell_failure(event: ToolEvent) -> bool:
    if event.name not in SHELL_TOOLS:
        return False
    if not extract_command_text(event):
        return False
    if event.is_error:
        return True
    out = event.result_content
    return bool(
        re.search(r"(Traceback \(most recent call last\)|FAILED\b|AssertionError|Exit code:\s*[1-9])", out)
    )


def _is_shell_success(event: ToolEvent) -> bool:
    if event.name not in SHELL_TOOLS:
        return False
    if not extract_command_text(event):
        return False
    return not _is_shell_failure(event)


def _is_edit_event(event: ToolEvent) -> tuple[bool, str | None, str]:
    """Return (is_edit, file_path, compact_diff_repr)."""
    if event.name in EDIT_TOOLS:
        path = event.file_path or event.input_data.get("file_path") or event.input_data.get("path") or event.input_data.get("TargetFile")
        norm = _normalize_rel_path(str(path)) if path else None
        old_s = event.input_data.get("old_string") or event.input_data.get("old_str") or ""
        new_s = event.input_data.get("new_string") or event.input_data.get("new_str") or event.input_data.get("content") or ""
        if old_s or new_s:
            diff_str = f"--- {norm}\n- {old_s[:180]}\n+ {new_s[:180]}"
        else:
            diff_str = f"edit {norm}: {str(event.input_data)[:200]}"
        return True, norm, diff_str
    return False, None, ""


def _is_revert_command(event: ToolEvent) -> tuple[bool, list[str]]:
    """Detect explicit git checkout/restore reverts of a file during debugging."""
    if event.name not in SHELL_TOOLS:
        return False, []
    cmd = extract_command_text(event)
    if re.search(r"\bgit\s+(checkout\s+--|restore)\s+", cmd):
        paths = [_normalize_rel_path(p) for p in FILE_PATH_PATTERN.findall(cmd)]
        return True, paths
    return False, []


def _is_targeted_probe(event: ToolEvent, witness_files: set[str], target_scope: str) -> str | None:
    """Return compact probe description if event is a read-only check targeting witness_files/target_scope."""
    scope_prefix = target_scope.strip("/")
    if event.name in READ_TOOLS:
        path = _normalize_rel_path(
            str(event.file_path or event.input_data.get("file_path") or event.input_data.get("path") or "")
        )
        if not path:
            return None
        if path in witness_files or (scope_prefix and path.startswith(scope_prefix)):
            return f"{event.name}({path})"
        return None
    if event.name in SHELL_TOOLS:
        cmd = extract_command_text(event)
        if any(cmd.startswith(prefix) for prefix in READ_ONLY_BASH_PREFIXES):
            if any(wf in cmd for wf in witness_files) or (scope_prefix and scope_prefix in cmd):
                return f"Bash({cmd[:140]})"
    return None


def _derive_target_scope(witness_files: Iterable[str], project: str | None) -> str:
    files = list(witness_files)
    if files:
        parent = posixpath.dirname(files[0])
        if parent and parent != ".":
            return parent
        return files[0]
    return project or ""


def extract_records_from_events(
    events: list[ToolEvent],
    provenance_commit: str | None = None,
) -> list[TraceGateRecord]:
    """Extract verified TraceGate records from a single ordered session event stream.

    Strict rules locked in FINAL_PROPOSAL.md:
    - Only extract when C_fail turns green (exit_code == 0) on identical normalized cmd_family.
    - witness_files = (error_stack_files ∩ net non-reverted diff files), fallback to target_scope-filtered net diff.
    - diagnostic_probes = last m=3 read-only probes targeting witness_files/target_scope before winning edit.
    - Total span strictly capped at 600 tokens.
    - Admission self-check: predicate MUST evaluate to PASS on provenance pre-recovery state.
    """
    records: list[TraceGateRecord] = []
    n = len(events)
    idx = 0

    while idx < n:
        fail_ev = events[idx]
        if not _is_shell_failure(fail_ev):
            idx += 1
            continue

        fail_cmd = extract_command_text(fail_ev)
        cmd_family = normalize_cmd_family(fail_cmd)
        error_class = normalize_error_class(fail_ev.result_content)
        if not cmd_family:
            idx += 1
            continue

        # Find first subsequent green run of the IDENTICAL cmd_family
        pass_idx = None
        for j in range(idx + 1, n):
            cand = events[j]
            if _is_shell_success(cand) and normalize_cmd_family(extract_command_text(cand)) == cmd_family:
                pass_idx = j
                break

        if pass_idx is None:
            # Original failing command never turned green -> do not emit memory
            idx += 1
            continue

        window = events[idx + 1 : pass_idx]

        # Track net non-reverted edits (preserving last edit per file, clearing on explicit git revert)
        net_edits_by_file: dict[str, list[tuple[int, str]]] = {}
        for offset, ev in enumerate(window):
            is_rev, rev_paths = _is_revert_command(ev)
            if is_rev:
                for rp in rev_paths:
                    net_edits_by_file.pop(rp, None)
                continue
            is_ed, fpath, diff_repr = _is_edit_event(ev)
            if is_ed and fpath:
                net_edits_by_file.setdefault(fpath, []).append((offset, diff_repr))

        if not net_edits_by_file:
            idx = pass_idx + 1
            continue

        error_files = set(extract_error_files(fail_ev.result_content))
        edited_files = set(net_edits_by_file.keys())
        intersected = sorted(error_files & edited_files)

        if intersected:
            witness_files = intersected
            target_scope = _derive_target_scope(witness_files, fail_ev.project)
        else:
            # Fallback: scope by primary error file dir or project, then filter edited files
            fallback_scope = _derive_target_scope(sorted(error_files), fail_ev.project)
            scoped_edits = [
                f for f in sorted(edited_files)
                if not fallback_scope or f.startswith(fallback_scope.strip("/") + "/") or f == fallback_scope
            ]
            witness_files = scoped_edits if scoped_edits else sorted(edited_files)
            target_scope = _derive_target_scope(witness_files, fail_ev.project)

        witness_set = set(witness_files)

        # Find index of first winning edit touching witness_files to isolate pre-edit diagnostic probes
        first_winning_edit_offset = min(
            net_edits_by_file[f][0][0] for f in witness_files if f in net_edits_by_file
        )
        probes: list[str] = []
        for offset, ev in enumerate(window):
            if offset >= first_winning_edit_offset:
                break
            probe_str = _is_targeted_probe(ev, witness_set, target_scope)
            if probe_str:
                probes.append(probe_str)
        probes = probes[-MAX_DIAGNOSTIC_PROBES:]

        # Build bounded 4-slot Net-Recovery Span
        trigger_text = _truncate(f"cmd: {fail_cmd}\nerror({error_class}): {fail_ev.result_content}", MAX_TRIGGER_CHARS)
        probes_joined = _truncate("\n".join(probes), MAX_PROBES_CHARS)
        final_probes = [p for p in probes_joined.splitlines() if p.strip()]
        diff_chunks = [net_edits_by_file[f][-1][1] for f in witness_files if f in net_edits_by_file]
        net_edit_diff = _truncate("\n".join(diff_chunks), MAX_DIFF_CHARS)
        verification_cmd = _truncate(extract_command_text(events[pass_idx]), MAX_VERIFY_CHARS)

        predicate = Predicate(
            error_class=error_class,
            cmd_family=cmd_family,
            target_scope=target_scope,
        )

        # Admission Self-Check: MUST evaluate to PASS on provenance pre-recovery state
        prov_scope = _derive_target_scope(witness_files, fail_ev.project)
        if not predicate.matches(error_class=error_class, cmd_family=cmd_family, current_scope=prov_scope):
            idx = pass_idx + 1
            continue

        rec_key = f"{fail_ev.session_id}:{fail_ev.tool_use_id}:{cmd_family}:{error_class}"
        record_id = "tg_" + hashlib.sha256(rec_key.encode("utf-8")).hexdigest()[:12]

        records.append(
            TraceGateRecord(
                record_id=record_id,
                provenance_session_id=fail_ev.session_id,
                provenance_commit=provenance_commit or fail_ev.commit_sha,
                predicate=predicate,
                witness_files=witness_files,
                span=RecoverySpan(
                    trigger=trigger_text,
                    diagnostic_probes=final_probes,
                    net_edit_diff=net_edit_diff,
                    verification_cmd=verification_cmd,
                ),
            )
        )
        idx = pass_idx + 1

    return records

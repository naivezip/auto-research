"""Zero-LLM query-time applicability gate and drift-induced representation degradation."""

from __future__ import annotations

import subprocess
from pathlib import Path
from typing import Iterable

from .models import GateDecision, TraceGateRecord


def detect_git_drift(
    repo_path: str | Path,
    provenance_commit: str | None,
    witness_files: Iterable[str],
) -> list[str]:
    """Return subset of witness_files modified, renamed, or deleted since provenance_commit."""
    files = [f.strip().lstrip("./") for f in witness_files if f.strip()]
    if not files or not provenance_commit:
        return []
    try:
        proc = subprocess.run(
            ["git", "-C", str(repo_path), "diff", "--name-status", f"{provenance_commit}..HEAD", "--", *files],
            capture_output=True,
            text=True,
            timeout=5,
            check=False,
        )
    except (OSError, subprocess.SubprocessError):
        return []

    if proc.returncode != 0:
        return []

    drifted: list[str] = []
    for line in proc.stdout.splitlines():
        parts = line.split("\t")
        if len(parts) >= 2:
            changed = parts[1].strip().lstrip("./")
            if changed in files and changed not in drifted:
                drifted.append(changed)
    return drifted


def hydrate_span(record: TraceGateRecord, drifted_files: list[str]) -> GateDecision:
    """Hydrate a matched record with zero-LLM drift-induced representation degradation."""
    probes_block = "\n".join(f"  - {p}" for p in record.span.diagnostic_probes) or "  - (none)"
    if drifted_files:
        prompt = (
            f"[TraceGate: {record.record_id} | DRIFTED_WITNESS: EDIT_OMITTED]\n"
            f"Drifted files since provenance: {', '.join(drifted_files)}\n"
            "ACTION REQUIRED: Prior edit was omitted because witness files changed. "
            "You MUST read/inspect the current drifted files above BEFORE proposing any patch; "
            "do NOT guess edits from the previous trigger.\n"
            f"Previous Trigger:\n{record.span.trigger}\n"
            f"Diagnostic Probes (run/verify against current code first):\n{probes_block}\n"
            f"Verification Command: {record.span.verification_cmd}"
        )
        status = "PASS_DRIFTED"
    else:
        prompt = (
            f"[TraceGate: {record.record_id} | FRESH_WITNESS]\n"
            f"Previous Trigger:\n{record.span.trigger}\n"
            f"Diagnostic Probes:\n{probes_block}\n"
            f"Net Recovery Edit:\n{record.span.net_edit_diff}\n"
            f"Verification Command: {record.span.verification_cmd}"
        )
        status = "PASS_FRESH"

    est_tokens = max(1, (len(prompt) + 3) // 4)
    return GateDecision(
        status=status,
        record_id=record.record_id,
        hydrated_prompt=prompt,
        drifted_files=list(drifted_files),
        estimated_tokens=est_tokens,
    )


def _looks_like_file(scope: str) -> bool:
    s = scope.strip().strip("/")
    if not s:
        return False
    base = s.rsplit("/", 1)[-1]
    return "." in base


def evaluate_gate(
    records: Iterable[TraceGateRecord],
    error_class: str,
    cmd_family: str,
    current_scope: str,
    repo_path: str | Path | None = None,
    changed_files_override: set[str] | None = None,
) -> GateDecision:
    """Evaluate active TraceGate records deterministically in O(1) per record (zero LLM).

    Returns ABSTAIN (default-safe silence) if no active structured predicate matches.
    When current_scope is a concrete file path and a record carries witness_files,
    require exact witness-file membership to prevent sibling-file collisions in shared stores.
    """
    norm_curr = current_scope.strip().lstrip("./").strip("/")
    curr_is_file = _looks_like_file(norm_curr)

    for rec in records:
        if not rec.active:
            continue
        if not rec.predicate.matches(
            error_class=error_class,
            cmd_family=cmd_family,
            current_scope=norm_curr,
        ):
            continue
        if curr_is_file and rec.witness_files:
            norm_witness = {w.strip().lstrip("./").strip("/") for w in rec.witness_files}
            if norm_curr not in norm_witness:
                continue

        if changed_files_override is not None:
            drifted = [f for f in rec.witness_files if f in changed_files_override]
        elif repo_path is not None:
            drifted = detect_git_drift(repo_path, rec.provenance_commit, rec.witness_files)
        else:
            drifted = []
        return hydrate_span(rec, drifted)

    return GateDecision(status="ABSTAIN")

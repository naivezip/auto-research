"""De-confounded baseline & ablation arms for TraceGate M2/M3/M4 evaluation.

Implements all comparison cells specified in EXPERIMENT_PLAN.md without
introducing timing confounding:
  - Cell (0):     Stateless no-memory baseline
  - Cell (1,1):   FTS5 / BM25-style lexical RAG x Prose Summary (<= 600 tokens)
  - Cell (1,2):   FTS5 / BM25-style lexical RAG x Net-Recovery Span (<= 600 tokens)
  - Cell (2,1):   Deterministic Structured Predicate x Prose Summary (<= 600 tokens)
  - Cell (2,2):   TraceGate (Deterministic Structured Predicate x Net-Recovery Span + Drift Degradation)
  - External:     Cross-Session Scroll (ungated raw log excerpt over matching scope/command)

And Block 3 (M3) 1D ablations:
  - Drift policies: `no_check`, `binary_delete`, `llm_diff_judge`, `edit_stripping`
  - Fallback policy: `strict` (PASS / ABSTAIN) vs `fts5_fallback`
  - Trigger timing: `lazy` (failure/hotspot) vs `ambient` (session-start issue/scope match)
"""

from __future__ import annotations

import math
import re
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Iterable

from .gate import detect_git_drift, evaluate_gate, hydrate_span
from .models import GateDecision, TraceGateRecord

_TOKEN_RE = re.compile(r"[a-zA-Z0-9_./:-]+")


def _tokenize(text: str) -> list[str]:
    return [t.lower() for t in _TOKEN_RE.findall(text) if len(t) >= 2]


def _truncate_tokens(text: str, max_tokens: int = 600) -> tuple[str, int]:
    """Enforce strict token parity (1 token ~= 4 chars, matching ASSUMPTION_LEDGER.md §5)."""
    max_chars = max_tokens * 4
    if len(text) <= max_chars:
        return text, max(1, (len(text) + 3) // 4)
    clipped = text[: max(0, max_chars - 16)].rstrip() + "\n...[truncated]"
    return clipped, max(1, (len(clipped) + 3) // 4)


def format_prose_summary(record: TraceGateRecord, max_tokens: int = 600) -> tuple[str, int]:
    """Deterministic detached prose summary at matched token budget (<= 600 tokens).

    Used for Cell (1,1) and Cell (2,1) so the only difference vs Net-Recovery Span
    is representation structure (prose summary vs scoped 4-slot procedural span).
    """
    witness = ", ".join(record.witness_files) if record.witness_files else record.predicate.target_scope
    raw = (
        f"[Past Session Summary: {record.record_id}]\n"
        f"In a previous session ({record.provenance_session_id}) on {record.predicate.target_scope}, "
        f"running `{record.predicate.cmd_family}` failed with `{record.predicate.error_class}`. "
        f"The issue involved files ({witness}). "
        f"After inspecting the relevant module and updating the implementation, re-running "
        f"`{record.span.verification_cmd}` succeeded. "
        f"Trigger context: {record.span.trigger[:280]}"
    )
    return _truncate_tokens(raw, max_tokens=max_tokens)


def format_scroll_raw_excerpt(record: TraceGateRecord, max_tokens: int = 600) -> tuple[str, int]:
    """Cross-Session Scroll baseline: ungated raw execution log excerpt without drift stripping."""
    probes = " ; ".join(record.span.diagnostic_probes) if record.span.diagnostic_probes else "(none)"
    raw = (
        f"[Cross-Session Scroll Log: {record.provenance_session_id}]\n"
        f"CMD_FAMILY: {record.predicate.cmd_family} | ERROR: {record.predicate.error_class}\n"
        f"SCOPE: {record.predicate.target_scope} | FILES: {', '.join(record.witness_files)}\n"
        f"STDERR:\n{record.span.trigger}\n"
        f"PROBES: {probes}\n"
        f"DIFF:\n{record.span.net_edit_diff}\n"
        f"VERIFY: {record.span.verification_cmd}"
    )
    return _truncate_tokens(raw, max_tokens=max_tokens)


def retrieve_lexical_rag(
    records: Iterable[TraceGateRecord],
    query_text: str,
    min_score: float = 0.05,
) -> TraceGateRecord | None:
    """Deterministic BM25-like lexical retrieval over active records (zero LLM, reproducible)."""
    active = [r for r in records if r.active]
    if not active:
        return None
    q_tokens = _tokenize(query_text)
    if not q_tokens:
        return None

    docs: list[tuple[TraceGateRecord, Counter[str], int]] = []
    df: Counter[str] = Counter()
    for rec in active:
        doc_text = " ".join(
            [
                rec.predicate.error_class,
                rec.predicate.cmd_family,
                rec.predicate.target_scope,
                " ".join(rec.witness_files),
                rec.span.trigger,
                rec.span.net_edit_diff,
            ]
        )
        toks = _tokenize(doc_text)
        counts = Counter(toks)
        docs.append((rec, counts, max(1, len(toks))))
        for t in counts:
            df[t] += 1

    n_docs = len(docs)
    avgdl = sum(d[2] for d in docs) / n_docs
    k1, b = 1.5, 0.75

    best_rec: TraceGateRecord | None = None
    best_score = 0.0
    for rec, counts, dl in docs:
        score = 0.0
        for qt in q_tokens:
            tf = counts.get(qt, 0)
            if tf == 0:
                continue
            idf = math.log(1.0 + (n_docs - df[qt] + 0.5) / (df[qt] + 0.5))
            denom = tf + k1 * (1.0 - b + b * (dl / avgdl))
            score += idf * (tf * (k1 + 1.0) / denom)
        if score > best_score:
            best_score = score
            best_rec = rec

    if best_rec is None or best_score < min_score:
        return None
    return best_rec


@dataclass(frozen=True)
class ArmDecision:
    arm: str
    status: str  # PASS_FRESH | PASS_DRIFTED | PASS_UNGATED | PASS_PROSE | PASS_FALLBACK | ABSTAIN
    record_id: str | None = None
    hydrated_prompt: str = ""
    drifted_files: tuple[str, ...] = ()
    estimated_tokens: int = 0
    gating_llm_calls: int = 0


def _compute_drift(
    rec: TraceGateRecord,
    repo_path: str | Path | None,
    changed_files_override: set[str] | None,
) -> list[str]:
    if changed_files_override is not None:
        return [f for f in rec.witness_files if f in changed_files_override]
    if repo_path is not None:
        return detect_git_drift(repo_path, rec.provenance_commit, rec.witness_files)
    return []


def evaluate_arm(
    arm: str,
    records: list[TraceGateRecord],
    *,
    error_class: str,
    cmd_family: str,
    current_scope: str,
    query_text: str,
    repo_path: str | Path | None = None,
    changed_files_override: set[str] | None = None,
    llm_diff_judge_fn: Callable[[TraceGateRecord, list[str]], bool] | None = None,
) -> ArmDecision:
    """Evaluate a single experimental arm under identical lazy/ambient trigger inputs.

    Supported arms:
      - M2 Main 2x2:
          `cell_0_stateless`, `cell_1_1_rag_prose`, `cell_1_2_rag_span`,
          `cell_2_1_pred_prose`, `cell_2_2_tracegate`, `cross_session_scroll`
      - M3 Drift Policies (all using structured predicate matching):
          `m3_drift_no_check`, `m3_drift_binary_delete`,
          `m3_drift_llm_judge`, `m3_drift_edit_stripping`
      - M3 Fallback:
          `m3_fallback_fts5`
      - M3 Ambient Timing (session-start scope + issue retrieval without error_class):
          `m3_timing_ambient`
    """
    if arm == "cell_0_stateless":
        return ArmDecision(arm=arm, status="ABSTAIN")

    if arm in ("cell_1_1_rag_prose", "cell_1_2_rag_span", "cross_session_scroll"):
        rec = retrieve_lexical_rag(records, query_text)
        if rec is None:
            return ArmDecision(arm=arm, status="ABSTAIN")
        if arm == "cell_1_1_rag_prose":
            prompt, toks = format_prose_summary(rec)
            return ArmDecision(arm=arm, status="PASS_PROSE", record_id=rec.record_id, hydrated_prompt=prompt, estimated_tokens=toks)
        if arm == "cross_session_scroll":
            prompt, toks = format_scroll_raw_excerpt(rec)
            return ArmDecision(arm=arm, status="PASS_UNGATED", record_id=rec.record_id, hydrated_prompt=prompt, estimated_tokens=toks)
        # cell_1_2_rag_span: lexical RAG + ungated full 4-slot span (no drift stripping)
        dec = hydrate_span(rec, drifted_files=[])
        return ArmDecision(
            arm=arm,
            status="PASS_UNGATED",
            record_id=dec.record_id,
            hydrated_prompt=dec.hydrated_prompt,
            estimated_tokens=dec.estimated_tokens,
        )

    if arm == "m3_timing_ambient":
        # Ambient session-start trigger: matches by scope + issue text before any command fails.
        norm_curr = current_scope.strip().lstrip("./").strip("/")
        scoped = [
            r for r in records
            if r.active and (
                not norm_curr
                or norm_curr.startswith(r.predicate.target_scope)
                or r.predicate.target_scope.startswith(norm_curr)
                or norm_curr in r.witness_files
            )
        ]
        rec = retrieve_lexical_rag(scoped, query_text) if scoped else None
        if rec is None:
            return ArmDecision(arm=arm, status="ABSTAIN")
        drifted = _compute_drift(rec, repo_path, changed_files_override)
        dec = hydrate_span(rec, drifted)
        return ArmDecision(
            arm=arm,
            status=dec.status,
            record_id=dec.record_id,
            hydrated_prompt=dec.hydrated_prompt,
            drifted_files=tuple(dec.drifted_files),
            estimated_tokens=dec.estimated_tokens,
        )

    # All remaining arms use TraceGate's deterministic structured predicate first.
    tg_dec: GateDecision = evaluate_gate(
        records,
        error_class=error_class,
        cmd_family=cmd_family,
        current_scope=current_scope,
        repo_path=repo_path,
        changed_files_override=changed_files_override,
    )

    if tg_dec.status == "ABSTAIN":
        if arm == "m3_fallback_fts5":
            rec = retrieve_lexical_rag(records, query_text)
            if rec is not None:
                drifted = _compute_drift(rec, repo_path, changed_files_override)
                dec = hydrate_span(rec, drifted)
                return ArmDecision(
                    arm=arm,
                    status="PASS_FALLBACK",
                    record_id=dec.record_id,
                    hydrated_prompt=dec.hydrated_prompt,
                    drifted_files=tuple(dec.drifted_files),
                    estimated_tokens=dec.estimated_tokens,
                )
        return ArmDecision(arm=arm, status="ABSTAIN")

    rec_by_id = {r.record_id: r for r in records}
    matched = rec_by_id[tg_dec.record_id]  # type: ignore[index]

    if arm in ("cell_2_2_tracegate", "m3_drift_edit_stripping", "m3_fallback_fts5"):
        return ArmDecision(
            arm=arm,
            status=tg_dec.status,
            record_id=tg_dec.record_id,
            hydrated_prompt=tg_dec.hydrated_prompt,
            drifted_files=tuple(tg_dec.drifted_files),
            estimated_tokens=tg_dec.estimated_tokens,
        )

    if arm == "cell_2_1_pred_prose":
        prompt, toks = format_prose_summary(matched)
        return ArmDecision(
            arm=arm,
            status="PASS_PROSE",
            record_id=matched.record_id,
            hydrated_prompt=prompt,
            drifted_files=tuple(tg_dec.drifted_files),
            estimated_tokens=toks,
        )

    if arm == "m3_drift_no_check":
        dec = hydrate_span(matched, drifted_files=[])
        return ArmDecision(
            arm=arm,
            status="PASS_FRESH",
            record_id=dec.record_id,
            hydrated_prompt=dec.hydrated_prompt,
            drifted_files=tuple(tg_dec.drifted_files),
            estimated_tokens=dec.estimated_tokens,
        )

    if arm == "m3_drift_binary_delete":
        if tg_dec.drifted_files:
            return ArmDecision(
                arm=arm,
                status="ABSTAIN",
                record_id=matched.record_id,
                drifted_files=tuple(tg_dec.drifted_files),
            )
        return ArmDecision(
            arm=arm,
            status="PASS_FRESH",
            record_id=tg_dec.record_id,
            hydrated_prompt=tg_dec.hydrated_prompt,
            estimated_tokens=tg_dec.estimated_tokens,
        )

    if arm == "m3_drift_llm_judge":
        if not tg_dec.drifted_files:
            return ArmDecision(
                arm=arm,
                status="PASS_FRESH",
                record_id=tg_dec.record_id,
                hydrated_prompt=tg_dec.hydrated_prompt,
                estimated_tokens=tg_dec.estimated_tokens,
                gating_llm_calls=0,
            )
        # Invoke claim-relative LLM diff judge (arXiv:2609.25130 style) when drifted.
        still_valid = llm_diff_judge_fn(matched, tg_dec.drifted_files) if llm_diff_judge_fn else False
        if still_valid:
            dec = hydrate_span(matched, drifted_files=[])
            return ArmDecision(
                arm=arm,
                status="PASS_FRESH",
                record_id=dec.record_id,
                hydrated_prompt=dec.hydrated_prompt,
                drifted_files=tuple(tg_dec.drifted_files),
                estimated_tokens=dec.estimated_tokens,
                gating_llm_calls=1,
            )
        return ArmDecision(
            arm=arm,
            status="ABSTAIN",
            record_id=matched.record_id,
            drifted_files=tuple(tg_dec.drifted_files),
            gating_llm_calls=1,
        )

    raise ValueError(f"Unknown experimental arm: {arm}")

"""Core data structures for TraceGate."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Literal


@dataclass(frozen=True)
class ToolEvent:
    """Normalized execution event joined from Obelisk tool_calls + tool_results + messages."""

    tool_use_id: str
    session_id: str
    timestamp: str
    name: str
    input_data: dict[str, Any]
    file_path: str | None
    result_content: str
    is_error: bool
    cwd: str | None = None
    project: str | None = None
    git_branch: str | None = None
    commit_sha: str | None = None


@dataclass(frozen=True)
class Predicate:
    """Deterministic 3-field structured applicability predicate."""

    error_class: str
    cmd_family: str
    target_scope: str

    def matches(self, error_class: str, cmd_family: str, current_scope: str) -> bool:
        if self.error_class != error_class:
            return False
        if self.cmd_family != cmd_family:
            return False
        if not self.target_scope:
            return True
        norm_target = self.target_scope.strip("/")
        norm_curr = current_scope.strip("/")
        return (
            norm_curr == norm_target
            or norm_curr.startswith(norm_target + "/")
            or norm_target.startswith(norm_curr + "/")
        )


@dataclass(frozen=True)
class RecoverySpan:
    """Bounded 4-slot net-recovery span (<= 600 tokens total)."""

    trigger: str
    diagnostic_probes: list[str]
    net_edit_diff: str
    verification_cmd: str


@dataclass
class TraceGateRecord:
    """Persistent evidence-anchored procedural span record."""

    record_id: str
    provenance_session_id: str
    provenance_commit: str | None
    predicate: Predicate
    witness_files: list[str]
    span: RecoverySpan
    active: bool = True
    disconfirm_episodes: list[str] = field(default_factory=list)


@dataclass(frozen=True)
class GateDecision:
    """Result of O(1) query-time gating and drift-aware hydration."""

    status: Literal["PASS_FRESH", "PASS_DRIFTED", "ABSTAIN"]
    record_id: str | None = None
    hydrated_prompt: str = ""
    drifted_files: list[str] = field(default_factory=list)
    estimated_tokens: int = 0

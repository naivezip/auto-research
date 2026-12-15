"""TraceGate: Drift-Resilient Procedural Span Reuse over Obelisk Execution Logs."""

from .models import GateDecision, Predicate, RecoverySpan, ToolEvent, TraceGateRecord
from .extractor import (
    extract_records_from_events,
    normalize_cmd_family,
    normalize_error_class,
)
from .gate import detect_git_drift, evaluate_gate, hydrate_span
from .obelisk_reader import load_session_events, list_session_ids
from .store import TraceGateStore

__all__ = [
    "GateDecision",
    "Predicate",
    "RecoverySpan",
    "ToolEvent",
    "TraceGateRecord",
    "extract_records_from_events",
    "normalize_cmd_family",
    "normalize_error_class",
    "detect_git_drift",
    "evaluate_gate",
    "hydrate_span",
    "load_session_events",
    "list_session_ids",
    "TraceGateStore",
]

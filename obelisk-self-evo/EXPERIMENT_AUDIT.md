# ARIS Layer 1 & Layer 2 Audit Summary (`EXPERIMENT_AUDIT` + `RESULT_TO_CLAIM`)

> **Provenance**: `review_independence: "same-family"` | `acceptance_status: "provisional"` (independent cold-context Gemini subagents auditing raw code and raw JSON logs with zero executor framing).

## Layer 1 — Experiment Integrity Audit (`/experiment-audit`) on M1-v1
- **Verdict**: `WARN` (`TOKEN_TRUNCATION_CONFOUNDER_AND_UNDERPOWERED_ABLATIONS`)
- **Remediation Completed in M1-v2 / M1-v3**:
  1. Raised `max_tokens` from `1200` to `4096` and logged `finish_reason`.
  2. Unified all 24 sessions into one shared `tracegate.sqlite` store; fixed TraceGate v0.1 directory-scope sibling-file collision bug in `tracegate/gate.py` (`v0.2` witness-file anchoring).

## Layer 2 — Result-to-Claim Audit (`/result-to-claim`)
- **Verdict**: `FAIL` for immediate paper submission (`core_claims_unsupported_and_underpowered` — hold `/paper-writing` until C2/C3 & M2).
- **C1**: `PARTIALLY_SUPPORTED` | **C2**: `UNSUPPORTED` | **C3**: `UNSUPPORTED`.

"""Deterministic unit & integration tests for M2/M3/M4 baselines, harness, converter, and statistical analyzer."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from scripts.analyze_m2_results import analyze_runs, exact_mcnemar_p, render_latex_table, wilson_ci
from scripts.prepare_benchmark_jsonl import convert_memdev_bench, convert_swe_bench
from scripts.run_m2_m3_m4_harness import SUITE_ARMS, run_m4_longitudinal, run_suite_dry_diagnostics
from tracegate import Predicate, RecoverySpan, TraceGateRecord, TraceGateStore
from tracegate.baselines import evaluate_arm


def _make_record(rec_id: str, witness: str, scope: str = "src/auth") -> TraceGateRecord:
    return TraceGateRecord(
        record_id=rec_id,
        provenance_session_id=f"sess_{rec_id}",
        provenance_commit="deadbeef",
        predicate=Predicate(
            error_class="KeyError",
            cmd_family="pytest",
            target_scope=scope,
        ),
        witness_files=[witness],
        span=RecoverySpan(
            trigger=f"pytest {witness}\nKeyError: 'token_exp' in {witness}",
            diagnostic_probes=[f"Read {witness}"],
            net_edit_diff=f"--- a/{witness}\n+++ b/{witness}\n@@ -1 +1 @@\n-x = d['token_exp']\n+x = d.get('token_exp', 0)",
            verification_cmd=f"pytest {witness}",
        ),
    )


class TestM2Harness(unittest.TestCase):
    def test_m2_six_arms_routing_and_token_parity(self) -> None:
        rec = _make_record("tg_auth_1", "src/auth/login.py")
        query = "pytest src/auth/login.py KeyError token_exp"

        # Fresh high-relevance task
        for arm in SUITE_ARMS["m2"]:
            dec = evaluate_arm(
                arm,
                [rec],
                error_class="KeyError",
                cmd_family="pytest",
                current_scope="src/auth/login.py",
                query_text=query,
                changed_files_override=set(),
            )
            if arm == "cell_0_stateless":
                self.assertEqual(dec.status, "ABSTAIN")
            else:
                self.assertNotEqual(dec.status, "ABSTAIN", msg=f"{arm} should trigger on fresh match")
                self.assertLessEqual(dec.estimated_tokens, 600, msg=f"{arm} exceeded 600-token parity cap")

        # Distractor task (sibling file with same error_class)
        tg_distractor = evaluate_arm(
            "cell_2_2_tracegate",
            [rec],
            error_class="KeyError",
            cmd_family="pytest",
            current_scope="src/auth/billing.py",
            query_text="pytest src/auth/billing.py KeyError token_exp",
            changed_files_override=set(),
        )
        rag_distractor = evaluate_arm(
            "cell_1_1_rag_prose",
            [rec],
            error_class="KeyError",
            cmd_family="pytest",
            current_scope="src/auth/billing.py",
            query_text="pytest src/auth/billing.py KeyError token_exp",
            changed_files_override=set(),
        )
        self.assertEqual(tg_distractor.status, "ABSTAIN")
        self.assertEqual(rag_distractor.status, "PASS_PROSE")

    def test_m3_four_drift_policies_and_read_before_patch_guard(self) -> None:
        rec = _make_record("tg_auth_drift", "src/auth/login.py")
        kwargs = dict(
            error_class="KeyError",
            cmd_family="pytest",
            current_scope="src/auth/login.py",
            query_text="pytest src/auth/login.py KeyError",
            changed_files_override={"src/auth/login.py"},
        )

        no_chk = evaluate_arm("m3_drift_no_check", [rec], **kwargs)
        bin_del = evaluate_arm("m3_drift_binary_delete", [rec], **kwargs)
        judge_inv = evaluate_arm("m3_drift_llm_judge", [rec], llm_diff_judge_fn=lambda _r, _d: False, **kwargs)
        strip = evaluate_arm("m3_drift_edit_stripping", [rec], **kwargs)

        self.assertEqual(no_chk.status, "PASS_FRESH")
        self.assertIn("Net Recovery Edit:", no_chk.hydrated_prompt)

        self.assertEqual(bin_del.status, "ABSTAIN")

        self.assertEqual(judge_inv.status, "ABSTAIN")
        self.assertEqual(judge_inv.gating_llm_calls, 1)

        self.assertEqual(strip.status, "PASS_DRIFTED")
        self.assertEqual(strip.gating_llm_calls, 0)
        self.assertNotIn("Net Recovery Edit:", strip.hydrated_prompt)
        self.assertIn("Diagnostic Probes", strip.hydrated_prompt)
        self.assertIn("ACTION REQUIRED:", strip.hydrated_prompt)
        self.assertIn("MUST read/inspect", strip.hydrated_prompt)
        self.assertLessEqual(strip.estimated_tokens, 600)

    def test_m4_longitudinal_revocation_and_dry_run_cli(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            store = TraceGateStore(tmp_path / "tg.sqlite", revoke_threshold_k=2)
            store.upsert_record(_make_record("tg_stale_1", "src/auth/login.py"))

            stream = [
                {
                    "task_id": f"ep_{i}",
                    "stratum": "high_relevance_drifted",
                    "failing_cmd": "pytest src/auth/login.py",
                    "error_output": "KeyError: 'token_exp'",
                    "target_scope": "src/auth/login.py",
                    "changed_files": ["src/auth/login.py"],
                    "post_edit_rerun_error": "AssertionError",
                    "is_stale_span": True,
                }
                for i in range(4)
            ]
            diag = run_suite_dry_diagnostics(SUITE_ARMS["m2"], stream, store)
            self.assertEqual(diag["cell_2_2_tracegate"]["strata"]["high_relevance_drifted"]["drifted"], 4)

            m4 = run_m4_longitudinal(stream, store, dry_run=True)
            self.assertEqual(m4["max_injections_per_record"], 2)
            self.assertEqual(m4["revoked_records"], ["tg_stale_1"])
            self.assertEqual(m4["false_positive_evictions"], [])

            # End-to-end CLI smoke test in --dry-run mode
            tasks_file = tmp_path / "tasks.jsonl"
            tasks_file.write_text("\n".join(json.dumps(t) for t in stream), encoding="utf-8")
            out_file = tmp_path / "out.json"
            proc = subprocess.run(
                [
                    sys.executable,
                    str(ROOT / "scripts" / "run_m2_m3_m4_harness.py"),
                    "--suite",
                    "m2",
                    "--tasks",
                    str(tasks_file),
                    "--store-db",
                    str(tmp_path / "tg.sqlite"),
                    "--dry-run",
                    "--output",
                    str(out_file),
                ],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(proc.returncode, 0, msg=proc.stderr)
            self.assertTrue(out_file.exists())

    def test_benchmark_jsonl_converters_end_to_end(self) -> None:
        swe_rows = [
            {
                "instance_id": "pytest-dev__pytest-1001",
                "repo": "pytest-dev/pytest",
                "created_at": "2024-01-01T00:00:00Z",
                "problem_statement": "Fix marker parsing",
                "patch": "--- a/src/_pytest/mark.py\n+++ b/src/_pytest/mark.py\n@@ -1 +1 @@\n-a\n+b\n",
                "test_patch": "--- a/testing/test_mark.py\n+++ b/testing/test_mark.py\n",
            },
            {
                "instance_id": "pytest-dev__pytest-1002",
                "repo": "pytest-dev/pytest",
                "created_at": "2024-02-01T00:00:00Z",
                "problem_statement": "Follow-up marker bug",
                "patch": "--- a/src/_pytest/mark.py\n+++ b/src/_pytest/mark.py\n@@ -1 +1 @@\n-b\n+c\n",
                "test_patch": "--- a/testing/test_mark.py\n+++ b/testing/test_mark.py\n",
            },
            {
                "instance_id": "pytest-dev__pytest-1003",
                "repo": "pytest-dev/pytest",
                "created_at": "2024-03-01T00:00:00Z",
                "problem_statement": "Unrelated fixture bug",
                "patch": "--- a/src/_pytest/fixtures.py\n+++ b/src/_pytest/fixtures.py\n@@ -1 +1 @@\n-x\n+y\n",
                "test_patch": "--- a/testing/test_fixtures.py\n+++ b/testing/test_fixtures.py\n",
            },
        ]
        converted_swe = convert_swe_bench(swe_rows, repos={"pytest-dev/pytest"}, repo_root=None, max_tasks=10)
        self.assertEqual([t["stratum"] for t in converted_swe], ["high_relevance_fresh", "high_relevance_drifted", "distractor"])
        self.assertEqual(converted_swe[1]["changed_files"], ["src/_pytest/mark.py"])

        memdev_rows = [
            {
                "task_id": "md_01",
                "repo": "psf/requests",
                "scenario": "noisy_history",
                "issue": "Session cookie bug",
                "target_scope": "requests/sessions.py",
                "failing_cmd": "pytest tests/test_requests.py -q",
                "error_output": "KeyError: 'Set-Cookie'",
            }
        ]
        converted_md = convert_memdev_bench(memdev_rows, repos=None, repo_root=None, max_tasks=10)
        self.assertEqual(converted_md[0]["stratum"], "distractor")
        self.assertEqual(converted_md[0]["target_scope"], "requests/sessions.py")

    def test_statistical_analyzer_math_and_latex(self) -> None:
        self.assertAlmostEqual(exact_mcnemar_p(5, 0), 0.0625, places=6)
        lo, hi = wilson_ci(24, 24)
        self.assertGreater(lo, 0.85)
        self.assertEqual(hi, 1.0)

        synthetic_runs = [
            {"task_id": f"t{i}", "arm": "cell_0_stateless", "gate_status": "ABSTAIN", "resolved": i < 5, "prompt_tokens": 300, "finish_reason": "stop"}
            for i in range(10)
        ] + [
            {"task_id": f"t{i}", "arm": "cell_2_2_tracegate", "gate_status": "PASS_FRESH", "resolved": i < 9, "prompt_tokens": 410, "finish_reason": "stop"}
            for i in range(10)
        ]
        res = analyze_runs(synthetic_runs)
        self.assertEqual(res["arms"]["cell_2_2_tracegate"]["rescue_count"], 4)
        self.assertEqual(res["arms"]["cell_2_2_tracegate"]["harm_count"], 0)
        tex = render_latex_table(res)
        self.assertIn(r"\begin{table}", tex)
        self.assertIn(r"cell\_2\_2\_tracegate", tex)


    def test_v04_episode_level_revocation_eliminates_false_positives(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            store = TraceGateStore(tmp_path / "tg_v04.sqlite", revoke_threshold_k=2)
            store.upsert_record(_make_record("tg_valid_1", "src/auth/login.py"))
            store.upsert_record(_make_record("tg_stale_2", "src/auth/tokens.py", scope="src/auth/tokens.py"))

            # Valid record has 2 episodes where first edit failed tests, yet episode ultimately resolved=True
            valid_stream = [
                {
                    "task_id": f"valid_ep_{i}",
                    "stratum": "high_relevance_fresh",
                    "failing_cmd": "pytest src/auth/login.py",
                    "error_output": "KeyError: 'token_exp'",
                    "target_scope": "src/auth/login.py",
                    "changed_files": [],
                    "had_edit": True,
                    "post_edit_rerun_error": "AssertionError",
                    "resolved": True,
                    "is_stale_span": False,
                }
                for i in range(3)
            ]
            # Stale record fails to resolve twice after editing -> must be revoked at k=2
            stale_stream = [
                {
                    "task_id": f"stale_ep_{i}",
                    "stratum": "high_relevance_drifted",
                    "failing_cmd": "pytest src/auth/tokens.py",
                    "error_output": "KeyError: 'token_exp'",
                    "target_scope": "src/auth/tokens.py",
                    "changed_files": ["src/auth/tokens.py"],
                    "had_edit": True,
                    "post_edit_rerun_error": "AssertionError",
                    "resolved": False,
                    "is_stale_span": True,
                }
                for i in range(4)
            ]
            m4 = run_m4_longitudinal(valid_stream + stale_stream, store, dry_run=True, revocation_mode="episode_end")
            self.assertEqual(m4["revocation_mode"], "episode_end")
            self.assertEqual(m4["false_positive_evictions"], [])
            self.assertEqual(m4["false_positive_eviction_rate"], 0.0)
            self.assertEqual(m4["revoked_stale_records"], ["tg_stale_2"])
            self.assertEqual(m4["max_stale_injections_per_record"], 2)

    def test_cli_stratum_filter_and_repeat_multiseed(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            store = TraceGateStore(tmp_path / "tg_ms.sqlite")
            store.upsert_record(_make_record("tg_ms_1", "src/auth/login.py"))
            tasks = [
                {
                    "task_id": "t_fresh",
                    "stratum": "high_relevance_fresh",
                    "failing_cmd": "pytest src/auth/login.py",
                    "error_output": "KeyError: 'token_exp'",
                    "target_scope": "src/auth/login.py",
                    "changed_files": [],
                },
                {
                    "task_id": "t_drift",
                    "stratum": "high_relevance_drifted",
                    "failing_cmd": "pytest src/auth/login.py",
                    "error_output": "KeyError: 'token_exp'",
                    "target_scope": "src/auth/login.py",
                    "changed_files": ["src/auth/login.py"],
                },
            ]
            tasks_file = tmp_path / "tasks.jsonl"
            tasks_file.write_text("\n".join(json.dumps(t) for t in tasks), encoding="utf-8")
            out_file = tmp_path / "out_ms.json"
            proc = subprocess.run(
                [
                    sys.executable,
                    str(ROOT / "scripts" / "run_m2_m3_m4_harness.py"),
                    "--suite", "m2",
                    "--tasks", str(tasks_file),
                    "--store-db", str(tmp_path / "tg_ms.sqlite"),
                    "--stratum", "high_relevance_drifted",
                    "--repeat", "3",
                    "--dry-run",
                    "--output", str(out_file),
                ],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(proc.returncode, 0, msg=proc.stderr)
            report = json.loads(out_file.read_text(encoding="utf-8"))
            self.assertEqual(report["n_tasks"], 3)
            self.assertEqual(report["diagnostics"]["cell_2_2_tracegate"]["strata"]["high_relevance_drifted"]["drifted"], 3)

    def test_m4_records_truncation_and_token_telemetry(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            store = TraceGateStore(tmp_path / "tg_m4_tel.sqlite", revoke_threshold_k=2)
            store.upsert_record(_make_record("tg_tel_1", "src/auth/login.py"))
            stream = [
                {
                    "task_id": "ep_trunc_1",
                    "failing_cmd": "pytest src/auth/login.py",
                    "error_output": "KeyError: 'token_exp'",
                    "target_scope": "src/auth/login.py",
                    "changed_files": [],
                    "had_edit": False,
                    "resolved": False,
                    "finish_reason": "length",
                    "prompt_tokens": 1200,
                    "completion_tokens": 6144,
                    "is_stale_span": True,
                },
                {
                    "task_id": "ep_ok_2",
                    "failing_cmd": "pytest src/auth/login.py",
                    "error_output": "KeyError: 'token_exp'",
                    "target_scope": "src/auth/login.py",
                    "changed_files": [],
                    "had_edit": True,
                    "resolved": True,
                    "finish_reason": "stop",
                    "prompt_tokens": 800,
                    "completion_tokens": 300,
                    "is_stale_span": False,
                },
            ]
            m4 = run_m4_longitudinal(stream, store, dry_run=True, revocation_mode="episode_end")
            self.assertEqual(m4["truncated_runs"], 1)
            self.assertEqual(m4["mean_prompt_tokens"], 1000.0)
            self.assertEqual(m4["trace"][0]["finish_reason"], "length")
            self.assertEqual(m4["trace"][1]["finish_reason"], "stop")

    def test_multiseed_analyzer_avoids_pseudoreplication(self) -> None:
        runs = []
        for s in (1, 2, 3):
            for i in range(6):
                runs.append(
                    {
                        "task_id": f"t{i}__seed{s}",
                        "base_task_id": f"t{i}",
                        "seed": s,
                        "arm": "m3_drift_binary_delete",
                        "gate_status": "ABSTAIN",
                        "resolved": i < 2,
                        "prompt_tokens": 300,
                        "finish_reason": "stop",
                    }
                )
                runs.append(
                    {
                        "task_id": f"t{i}__seed{s}",
                        "base_task_id": f"t{i}",
                        "seed": s,
                        "arm": "m3_drift_edit_stripping",
                        "gate_status": "PASS_DRIFTED",
                        "resolved": i < (4 if s < 3 else 5),
                        "prompt_tokens": 420,
                        "finish_reason": "stop",
                    }
                )
        res = analyze_runs(runs)
        arm = res["arms"]["m3_drift_edit_stripping"]
        self.assertEqual(arm["n_seeds"], 3)
        self.assertEqual(arm["n_unique_tasks"], 6)
        self.assertIn("std_resolve_rate", arm)
        self.assertGreater(arm["std_resolve_rate"], 0.0)
        pt = res["paired_tests"]["m3_drift_edit_stripping_vs_m3_drift_binary_delete"]
        self.assertEqual(pt["paired_n_unique_tasks"], 6)
        self.assertEqual(set(pt["per_seed_mcnemar_p"].keys()), {"1", "2", "3"})
        self.assertIn("task_level_bootstrap_diff_95_ci", pt)
        tex = render_latex_table(res)
        self.assertIn(r"$\pm$", tex)


if __name__ == "__main__":
    unittest.main()

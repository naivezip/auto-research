#!/usr/bin/env python3
"""Unified M2 / M3 / M4 Evaluation Harness for TraceGate (MemDev-Bench / SWE-bench Stratified).

Implements EXPERIMENT_PLAN.md Blocks 2, 3, and 4 with strict ARIS integrity:
  - Block 2 (M2 Main 2x2): 6 arms under identical Lazy (Failure/Hotspot) timing:
      cell_0_stateless, cell_1_1_rag_prose, cell_1_2_rag_span,
      cell_2_1_pred_prose, cell_2_2_tracegate, cross_session_scroll
  - Block 3 (M3 1D Ablations):
      - m3_drift:    m3_drift_no_check, m3_drift_binary_delete, m3_drift_llm_judge, m3_drift_edit_stripping
      - m3_timing:   m3_timing_ambient vs cell_2_2_tracegate (lazy)
      - m3_fallback: cell_2_2_tracegate (strict) vs m3_fallback_fts5
  - Block 4 (M4 Longitudinal Revocation):
      Sequential multi-task repository stream tracking repeat failures per stale span
      and false-positive eviction rate under k=2 distinct-episode revocation.

Supports:
  - `--dry-run`: $0 zero-LLM routing, token-parity, and drift-rate verification.
  - `--backend ollama` ($0 local GPU) or `--backend openai` (OpenAI / DeepSeek / OpenRouter).
  - `--agent-steps N`: single-shot (`1`) or multi-step READ/GREP/EDIT tool loop (`> 1`) inside
    isolated `git worktree` checkouts at `base_commit` with SWE-bench `test_patch` verification.
  - `--workers N`: thread-safe parallel execution with resumable JSONL checkpointing.
"""

from __future__ import annotations

import argparse
import concurrent.futures
import json
import os
import re
import subprocess
import sys
import tempfile
import threading
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from tracegate import (
    TraceGateStore,
    extract_records_from_events,
    list_session_ids,
    load_session_events,
    normalize_cmd_family,
    normalize_error_class,
)
from tracegate.baselines import ArmDecision, evaluate_arm

SUITE_ARMS: dict[str, list[str]] = {
    "m2": [
        "cell_0_stateless",
        "cell_1_1_rag_prose",
        "cell_1_2_rag_span",
        "cell_2_1_pred_prose",
        "cell_2_2_tracegate",
        "cross_session_scroll",
    ],
    "m3_drift": [
        "m3_drift_no_check",
        "m3_drift_binary_delete",
        "m3_drift_llm_judge",
        "m3_drift_edit_stripping",
    ],
    "m3_timing": [
        "m3_timing_ambient",
        "cell_2_2_tracegate",
    ],
    "m3_fallback": [
        "cell_2_2_tracegate",
        "m3_fallback_fts5",
    ],
}

_CHECKPOINT_LOCK = threading.Lock()
_WORKTREE_LOCKS: dict[str, threading.Lock] = {}
_WORKTREE_LOCKS_GUARD = threading.Lock()


def _repo_lock(repo_path: str | Path) -> threading.Lock:
    key = str(Path(repo_path).resolve())
    with _WORKTREE_LOCKS_GUARD:
        lock = _WORKTREE_LOCKS.get(key)
        if lock is None:
            lock = threading.Lock()
            _WORKTREE_LOCKS[key] = lock
        return lock


def call_llm(
    backend: str,
    model: str,
    prompt: str | list[dict[str, str]],
    *,
    base_url: str | None = None,
    max_tokens: int = 4096,
    temperature: float = 0.0,
    seed: int | None = None,
    retries: int = 4,
) -> dict[str, Any]:
    """Call local Ollama or OpenAI-compatible API, recording finish_reason to catch truncation."""
    last_err: Exception | None = None
    for attempt in range(retries + 1):
        t0 = time.monotonic()
        try:
            if backend == "ollama":
                prompt_str = (
                    prompt
                    if isinstance(prompt, str)
                    else "\n\n".join(f"[{m['role']}]\n{m['content']}" for m in prompt)
                )
                url = (base_url or "http://127.0.0.1:11434").rstrip("/") + "/api/generate"
                payload = json.dumps(
                    {
                        "model": model,
                        "prompt": prompt_str,
                        "stream": False,
                        "options": {
                            "temperature": temperature,
                            "num_predict": max_tokens,
                            **({"seed": int(seed)} if seed is not None else {}),
                        },
                    }
                ).encode("utf-8")
                req = urllib.request.Request(url, data=payload, headers={"Content-Type": "application/json"})
                with urllib.request.urlopen(req, timeout=240) as resp:
                    data = json.loads(resp.read().decode("utf-8"))
                return {
                    "text": data.get("response", ""),
                    "prompt_tokens": int(data.get("prompt_eval_count", len(prompt_str) // 4)),
                    "completion_tokens": int(data.get("eval_count", 0)),
                    "finish_reason": data.get("done_reason", "stop"),
                    "latency_s": round(time.monotonic() - t0, 3),
                }

            api_key = os.environ.get("OPENAI_API_KEY", "")
            if not api_key:
                raise RuntimeError("OPENAI_API_KEY is required when using --backend openai")
            messages = (
                [{"role": "user", "content": prompt}]
                if isinstance(prompt, str)
                else prompt
            )
            url = (base_url or "https://api.openai.com/v1").rstrip("/") + "/chat/completions"
            body: dict[str, Any] = {
                "model": model,
                "messages": messages,
                "temperature": temperature,
                "max_tokens": max_tokens,
            }
            if seed is not None:
                body["seed"] = int(seed)
            payload = json.dumps(body).encode("utf-8")
            req = urllib.request.Request(
                url,
                data=payload,
                headers={"Content-Type": "application/json", "Authorization": f"Bearer {api_key}"},
            )
            with urllib.request.urlopen(req, timeout=240) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            choice = data["choices"][0]
            usage = data.get("usage", {})
            est_len = sum(len(m.get("content", "")) for m in messages) // 4
            return {
                "text": choice["message"].get("content") or "",
                "prompt_tokens": int(usage.get("prompt_tokens", est_len)),
                "completion_tokens": int(usage.get("completion_tokens", 0)),
                "finish_reason": choice.get("finish_reason", "unknown"),
                "latency_s": round(time.monotonic() - t0, 3),
            }
        except (urllib.error.HTTPError, urllib.error.URLError, TimeoutError, json.JSONDecodeError, KeyError) as exc:
            last_err = exc
            if isinstance(exc, urllib.error.HTTPError) and exc.code in (400, 401, 403, 404):
                raise
            if attempt < retries:
                time.sleep(min(20.0, 2.0 ** attempt))
                continue
            raise last_err
    raise RuntimeError(f"LLM call failed: {last_err}")


def make_llm_diff_judge(backend: str, model: str, base_url: str | None) -> Any:
    """Build a claim-relative LLM diff judge (arXiv:2609.25130 style) for M3 drift ablation."""

    def _judge(record: Any, drifted_files: list[str]) -> bool:
        prompt = (
            "You are a code-change applicability judge. Determine whether the historical recovery "
            "edit below is STILL VALID despite the witness files having changed.\n"
            f"Drifted files: {', '.join(drifted_files)}\n"
            f"Historical Trigger:\n{record.span.trigger}\n"
            f"Historical Edit:\n{record.span.net_edit_diff}\n"
            "Reply strictly with VALID or INVALID."
        )
        out = call_llm(backend, model, prompt, base_url=base_url, max_tokens=16, temperature=0.0)
        return "VALID" in out["text"].upper() and "INVALID" not in out["text"].upper()

    return _judge


def _worktree_env(wt: Path, python_bin: str | None = None) -> dict[str, str]:
    env = os.environ.copy()
    py_paths = [str(wt)]
    if (wt / "src").is_dir():
        py_paths.insert(0, str(wt / "src"))
    if env.get("PYTHONPATH"):
        py_paths.append(env["PYTHONPATH"])
    env["PYTHONPATH"] = os.pathsep.join(py_paths)
    py_exec = python_bin or sys.executable
    py_dir = os.path.dirname(os.path.abspath(py_exec))
    if py_dir:
        env["PATH"] = py_dir + os.pathsep + env.get("PATH", "")
    return env


def _prepare_worktree_stubs(wt: Path) -> None:
    """Populate setuptools_scm _version.py stub if running pytest repo directly from worktree."""
    ver_file = wt / "src" / "_pytest" / "_version.py"
    if (wt / "src" / "_pytest").is_dir() and not ver_file.exists():
        ver_file.write_text('version = "7.2.0"\nversion_tuple = (7, 2, 0)\n', encoding="utf-8")


def _extract_patch_files(patch_text: str) -> list[str]:
    files: list[str] = []
    for line in (patch_text or "").splitlines():
        if line.startswith("+++ b/"):
            f = line[6:].strip()
            if f and f != "/dev/null" and f not in files:
                files.append(f)
    return files


def _run_verify_in_worktree(
    wt: Path,
    verify_cmd: str,
    *,
    test_patch: str | None = None,
    python_bin: str | None = None,
    timeout: int = 120,
) -> dict[str, Any]:
    """Ensure ground-truth test_patch is cleanly applied and run verify_cmd."""
    _prepare_worktree_stubs(wt)
    test_files = _extract_patch_files(test_patch) if test_patch else []
    if test_patch:
        if test_files:
            subprocess.run(
                ["git", "-C", str(wt), "checkout", "--", *test_files],
                capture_output=True,
                text=True,
                check=False,
            )
            for tf in test_files:
                p = wt / tf
                if p.exists():
                    # Check if file is untracked (newly added by test_patch)
                    ls = subprocess.run(
                        ["git", "-C", str(wt), "ls-files", "--error-unmatch", tf],
                        capture_output=True,
                        text=True,
                        check=False,
                    )
                    if ls.returncode != 0:
                        p.unlink(missing_ok=True)
        tp = subprocess.run(
            ["git", "-C", str(wt), "apply", "--whitespace=nowarn", "-"],
            input=test_patch,
            capture_output=True,
            text=True,
            check=False,
        )
        if tp.returncode != 0:
            return {
                "applied": True,
                "resolved": False,
                "exit_code": 99,
                "error_output": f"test_patch apply failed: {tp.stderr.strip()}",
            }
    try:
        test_proc = subprocess.run(
            verify_cmd,
            cwd=str(wt),
            shell=True,
            env=_worktree_env(wt, python_bin),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout,
            check=False,
        )
        combined = (test_proc.stdout + "\n" + test_proc.stderr).strip()
        return {
            "applied": True,
            "resolved": test_proc.returncode == 0,
            "exit_code": test_proc.returncode,
            "error_output": combined[-2000:],
        }
    except subprocess.TimeoutExpired:
        return {
            "applied": True,
            "resolved": False,
            "exit_code": 124,
            "error_output": f"TimeoutError: verify_cmd exceeded {timeout}s",
        }


def verify_patch_in_git_worktree(
    repo_path: str | Path,
    patch_text: str,
    verify_cmd: str,
    *,
    base_commit: str | None = None,
    test_patch: str | None = None,
    python_bin: str | None = None,
) -> dict[str, Any]:
    """Apply a unified diff inside an isolated temporary git worktree and run verify_cmd."""
    repo = Path(repo_path).resolve()
    commit = base_commit or "HEAD"
    with tempfile.TemporaryDirectory(prefix="tg_eval_") as tmp:
        wt = Path(tmp) / "worktree"
        with _repo_lock(repo):
            add_proc = subprocess.run(
                ["git", "-C", str(repo), "worktree", "add", "--detach", str(wt), commit],
                capture_output=True,
                text=True,
                check=False,
            )
        if add_proc.returncode != 0:
            return {"applied": False, "resolved": False, "error_output": add_proc.stderr}
        try:
            apply_proc = subprocess.run(
                ["git", "-C", str(wt), "apply", "--whitespace=nowarn", "-"],
                input=patch_text,
                capture_output=True,
                text=True,
                check=False,
            )
            if apply_proc.returncode != 0:
                return {
                    "applied": False,
                    "resolved": False,
                    "error_output": apply_proc.stderr.strip(),
                }
            return _run_verify_in_worktree(
                wt,
                verify_cmd,
                test_patch=test_patch,
                python_bin=python_bin,
            )
        finally:
            with _repo_lock(repo):
                subprocess.run(
                    ["git", "-C", str(repo), "worktree", "remove", "--force", str(wt)],
                    capture_output=True,
                    text=True,
                    check=False,
                )


def extract_unified_diff(response_text: str) -> str:
    """Extract a ```diff fenced block if present, otherwise return raw text."""
    if "```diff" in response_text:
        after = response_text.split("```diff", 1)[1]
        return after.split("```", 1)[0].strip() + "\n"
    if "```" in response_text:
        after = response_text.split("```", 1)[1]
        return after.split("```", 1)[0].strip() + "\n"
    return response_text.strip() + "\n"


_READ_RE = re.compile(r"^\s*READ\s+([\w./-]+(?:\.[a-zA-Z0-9]+|/\S+))(?:\s+(\d+)(?:\s+(\d+))?)?\s*$", re.MULTILINE)
_GREP_RE = re.compile(r'^\s*GREP\s+(?:"([^"]+)"|\'([^\']+)\'|(\S+))(?:\s+([\w./-]+))?\s*$', re.MULTILINE)
_EDIT_HEADER_RE = re.compile(r"^\s*EDIT\s+(\S+)\s*$", re.MULTILINE)
_SEARCH_BLOCK_RE = re.compile(r"<<<SEARCH\r?\n(.*?)\r?\n===\r?\n(.*?)\r?\n>>>", re.DOTALL)


def _exec_read(wt: Path, rel_path: str, start: int = 1, end: int = 120) -> str:
    target = (wt / rel_path.lstrip("./")).resolve()
    if not str(target).startswith(str(wt.resolve())) or not target.is_file():
        return f"ERROR: file not found: {rel_path}"
    lines = target.read_text(encoding="utf-8", errors="replace").splitlines()
    s = max(1, start)
    e = min(len(lines), max(s, min(end, s + 159)))
    numbered = [f"{i}: {lines[i - 1]}" for i in range(s, e + 1)]
    return f"FILE {rel_path} (lines {s}-{e} of {len(lines)}):\n" + "\n".join(numbered)


def _exec_grep(wt: Path, pattern: str, rel_path: str = ".") -> str:
    target = (wt / rel_path.lstrip("./")).resolve()
    if not str(target).startswith(str(wt.resolve())) or not target.exists():
        return f"ERROR: path not found: {rel_path}"
    try:
        proc = subprocess.run(
            ["git", "-C", str(wt), "grep", "-n", "-I", "-F", pattern, "--", rel_path.lstrip("./")],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=15,
            check=False,
        )
    except subprocess.TimeoutExpired:
        return f"GREP '{pattern}' in {rel_path}: (timed out)"
    hits = proc.stdout.splitlines()[:40]
    if not hits:
        return f"GREP '{pattern}' in {rel_path}: (no matches)"
    return f"GREP '{pattern}' in {rel_path} ({len(hits)} shown):\n" + "\n".join(hits)


def _apply_edit_blocks(wt: Path, response_text: str) -> tuple[bool, str]:
    """Apply EDIT <path> with <<<SEARCH / === / >>> blocks, or fallback to ```diff```."""
    edit_matches = list(_EDIT_HEADER_RE.finditer(response_text))
    if edit_matches:
        applied_any = False
        errors: list[str] = []
        for idx, em in enumerate(edit_matches):
            rel_path = em.group(1).strip().strip("`\"'")
            seg_start = em.end()
            seg_end = edit_matches[idx + 1].start() if idx + 1 < len(edit_matches) else len(response_text)
            segment = response_text[seg_start:seg_end]
            blocks = _SEARCH_BLOCK_RE.findall(segment)
            if not blocks:
                errors.append(f"No <<<SEARCH ... === ... >>> block found under EDIT {rel_path}")
                continue
            target = (wt / rel_path.lstrip("./")).resolve()
            if not str(target).startswith(str(wt.resolve())) or not target.is_file():
                errors.append(f"File not found: {rel_path}")
                continue
            content = target.read_text(encoding="utf-8", errors="replace")
            updated = content
            file_ok = True
            for old_txt, new_txt in blocks:
                if old_txt in updated:
                    updated = updated.replace(old_txt, new_txt, 1)
                else:
                    # Try normalized line endings
                    old_lf = old_txt.replace("\r\n", "\n")
                    upd_lf = updated.replace("\r\n", "\n")
                    if old_lf in upd_lf:
                        updated = upd_lf.replace(old_lf, new_txt.replace("\r\n", "\n"), 1)
                    else:
                        errors.append(f"SEARCH block not found in {rel_path}: {old_txt[:80]!r}")
                        file_ok = False
                        break
            if file_ok and updated != content:
                target.write_text(updated, encoding="utf-8")
                applied_any = True
        if applied_any and not errors:
            return True, "Applied EDIT blocks cleanly."
        if applied_any:
            return True, "Partially applied with warnings: " + "; ".join(errors)
        return False, "; ".join(errors) or "No edits applied."

    if "```diff" in response_text:
        patch_text = extract_unified_diff(response_text)
        proc = subprocess.run(
            ["git", "-C", str(wt), "apply", "--whitespace=nowarn", "-"],
            input=patch_text,
            capture_output=True,
            text=True,
            check=False,
        )
        if proc.returncode == 0:
            return True, "Applied unified diff cleanly."
        return False, f"git apply failed: {proc.stderr.strip()}"

    return False, "No READ, GREP, EDIT, or ```diff``` action found."


def run_agent_in_worktree(
    arm: str,
    task: dict[str, Any],
    records: list[Any],
    *,
    backend: str,
    model: str,
    base_url: str | None,
    max_tokens: int,
    agent_steps: int,
    judge_fn: Any | None,
    python_bin: str | None = None,
    temperature: float = 0.0,
    seed: int | None = None,
) -> tuple[ArmDecision, dict[str, Any]]:
    """Run a bounded multi-step READ/GREP/EDIT agent inside an isolated git worktree at base_commit."""
    repo = Path(task["repo_path"]).resolve()
    commit = task.get("base_commit") or "HEAD"
    query_text = " ".join(
        [
            task.get("issue", ""),
            task.get("failing_cmd", ""),
            task.get("error_output", ""),
            task.get("target_scope", ""),
        ]
    )

    with tempfile.TemporaryDirectory(prefix="tg_agent_") as tmp:
        wt = Path(tmp) / "worktree"
        with _repo_lock(repo):
            add_proc = subprocess.run(
                ["git", "-C", str(repo), "worktree", "add", "--detach", str(wt), commit],
                capture_output=True,
                text=True,
                check=False,
            )
        if add_proc.returncode != 0:
            dec = ArmDecision(arm=arm, status="ABSTAIN")
            return dec, {
                "steps": 0,
                "reads": 0,
                "edit_attempts": 0,
                "applied": False,
                "resolved": False,
                "prompt_tokens": 0,
                "completion_tokens": 0,
                "finish_reason": "worktree_error",
                "latency_s": 0.0,
                "first_post_edit_error": "WorktreeError",
            }
        try:
            dec = evaluate_arm(
                arm,
                records,
                error_class=normalize_error_class(task.get("error_output", "")),
                cmd_family=normalize_cmd_family(task.get("failing_cmd", "")),
                current_scope=task.get("target_scope", ""),
                query_text=query_text,
                repo_path=wt,
                changed_files_override=set(task["changed_files"]) if "changed_files" in task else None,
                llm_diff_judge_fn=judge_fn if arm == "m3_drift_llm_judge" else None,
            )

            system_msg = (
                "You are an autonomous Python software engineering agent fixing a real repository bug.\n"
                f"You have at most {agent_steps} steps. In each response, output ONE of these tool actions:\n"
                "1. Inspect lines of a file (up to 160 lines):\n"
                "   READ <relative_path> <start_line> <end_line>\n"
                "2. Search for an exact substring in a file or directory:\n"
                "   GREP \"<pattern>\" <relative_path_or_dir>\n"
                "3. Apply a fix (you may include multiple <<<SEARCH blocks for a file; tests will run automatically):\n"
                "   EDIT <relative_path>\n"
                "   <<<SEARCH\n"
                "   exact existing lines from the file\n"
                "   ===\n"
                "   replacement lines\n"
                "   >>>\n"
                "Rules: You may emit multiple READ/GREP commands in a single turn to save steps, "
                "or emit EDIT once you know the exact lines to modify. Be concise."
            )
            mem_block = f"{dec.hydrated_prompt}\n\n" if dec.hydrated_prompt else ""
            user_init = (
                f"{mem_block}"
                f"Repository: {task.get('repo', '')}\n"
                f"Target Scope Hint: {task.get('target_scope', '')}\n"
                f"Issue:\n{task.get('issue', '')[:3000]}\n\n"
                f"Failing Command: {task.get('failing_cmd', '')}\n"
                f"Error Output:\n{task.get('error_output', '')[-2000:]}\n"
            )
            messages: list[dict[str, str]] = [
                {"role": "system", "content": system_msg},
                {"role": "user", "content": user_init},
            ]

            total_prompt_toks = 0
            total_comp_toks = 0
            total_latency = 0.0
            any_truncated = False
            last_finish = "stop"
            steps = 0
            reads = 0
            edit_attempts = 0
            applied_any = False
            resolved = False
            first_post_edit_error: str | None = None
            recorded_first_rerun = False

            for step_idx in range(1, agent_steps + 1):
                steps = step_idx
                llm_out = call_llm(
                    backend,
                    model,
                    messages,
                    base_url=base_url,
                    max_tokens=max_tokens,
                    temperature=temperature,
                    seed=seed,
                )
                total_prompt_toks += llm_out["prompt_tokens"]
                total_comp_toks += llm_out["completion_tokens"]
                total_latency += llm_out["latency_s"]
                last_finish = llm_out["finish_reason"]
                if last_finish == "length":
                    any_truncated = True

                reply = llm_out["text"]
                messages.append({"role": "assistant", "content": reply})

                has_edit = bool(_EDIT_HEADER_RE.search(reply)) or ("```diff" in reply)
                if has_edit:
                    edit_attempts += 1
                    ok, msg = _apply_edit_blocks(wt, reply)
                    if ok:
                        applied_any = True
                        ver = _run_verify_in_worktree(
                            wt,
                            task["verify_cmd"],
                            test_patch=task.get("test_patch"),
                            python_bin=python_bin,
                        )
                        if not recorded_first_rerun:
                            recorded_first_rerun = True
                            first_post_edit_error = (
                                None if ver["resolved"] else normalize_error_class(ver.get("error_output", ""))
                            )
                        if ver["resolved"]:
                            resolved = True
                            break
                        feedback = (
                            f"Edit applied ({msg}), but verification FAILED (exit={ver.get('exit_code')}):\n"
                            f"{ver.get('error_output', '')[-1500:]}\n"
                            f"Remaining steps: {agent_steps - step_idx}. Inspect or revise your EDIT."
                        )
                    else:
                        feedback = (
                            f"Edit could NOT be applied: {msg}\n"
                            f"Remaining steps: {agent_steps - step_idx}. Use READ to check exact lines and retry EDIT."
                        )
                    messages.append({"role": "user", "content": feedback})
                    continue

                tool_outputs: list[str] = []
                for m in list(_READ_RE.finditer(reply))[:4]:
                    reads += 1
                    rp = m.group(1).strip().strip("`\"'")
                    s_line = int(m.group(2)) if m.group(2) else 1
                    e_line = int(m.group(3)) if m.group(3) else s_line + 119
                    tool_outputs.append(_exec_read(wt, rp, s_line, e_line))
                for m in list(_GREP_RE.finditer(reply))[:4]:
                    reads += 1
                    pat = m.group(1) or m.group(2) or m.group(3) or ""
                    rp = (m.group(4) or ".").strip().strip("`\"'")
                    tool_outputs.append(_exec_grep(wt, pat, rp))

                if tool_outputs:
                    joined = "\n\n".join(tool_outputs)
                    if len(joined) > 10000:
                        joined = joined[:10000] + "\n...[output truncated]"
                    messages.append(
                        {
                            "role": "user",
                            "content": f"{joined}\n\nRemaining steps: {agent_steps - step_idx}.",
                        }
                    )
                else:
                    messages.append(
                        {
                            "role": "user",
                            "content": (
                                "No valid READ, GREP, or EDIT command detected. "
                                f"Remaining steps: {agent_steps - step_idx}. Please emit READ, GREP, or EDIT."
                            ),
                        }
                    )

            return dec, {
                "steps": steps,
                "reads": reads,
                "edit_attempts": edit_attempts,
                "applied": applied_any,
                "resolved": resolved,
                "prompt_tokens": total_prompt_toks,
                "completion_tokens": total_comp_toks,
                "finish_reason": "length" if any_truncated else last_finish,
                "latency_s": round(total_latency, 3),
                "first_post_edit_error": first_post_edit_error,
            }
        finally:
            with _repo_lock(repo):
                subprocess.run(
                    ["git", "-C", str(repo), "worktree", "remove", "--force", str(wt)],
                    capture_output=True,
                    text=True,
                    check=False,
                )


def ingest_obelisk_db(obelisk_db: Path, store: TraceGateStore, project: str | None = None) -> int:
    count = 0
    for sid in list_session_ids(obelisk_db, project=project, limit=2000):
        events = load_session_events(obelisk_db, sid)
        for rec in extract_records_from_events(events):
            store.upsert_record(rec)
            count += 1
    return count


def load_checkpoint(path: Path | None) -> dict[tuple[str, str], dict[str, Any]]:
    done: dict[tuple[str, str], dict[str, Any]] = {}
    if path is None or not path.exists():
        return done
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        row = json.loads(line)
        done[(row["task_id"], row["arm"])] = row
    return done


def append_checkpoint(path: Path | None, row: dict[str, Any]) -> None:
    if path is None:
        return
    with _CHECKPOINT_LOCK:
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(row, ensure_ascii=False) + "\n")


def run_suite_dry_diagnostics(
    arms: list[str],
    tasks: list[dict[str, Any]],
    store: TraceGateStore,
) -> dict[str, Any]:
    """Zero-LLM routing, token-parity, and drift-rate diagnostic across all requested arms."""
    records = store.list_active_records()
    summary: dict[str, Any] = {}
    for arm in arms:
        per_stratum: dict[str, dict[str, int]] = {}
        token_samples: list[int] = []
        gating_llm_calls = 0
        for task in tasks:
            stratum = task.get("stratum", "high_relevance_fresh")
            bucket = per_stratum.setdefault(stratum, {"total": 0, "triggered": 0, "drifted": 0, "abstain": 0})
            bucket["total"] += 1
            query_text = " ".join(
                [
                    task.get("issue", ""),
                    task.get("failing_cmd", ""),
                    task.get("error_output", ""),
                    task.get("target_scope", ""),
                ]
            )
            changed_override = set(task["changed_files"]) if "changed_files" in task else None
            if changed_override is None and task.get("repo_path") and task.get("base_commit"):
                # Evaluate git drift against task['base_commit'] (matching live worktree HEAD)
                target_file = task.get("target_scope", "").strip().lstrip("./")
                changed_set: set[str] = set()
                for rec in records:
                    if rec.active and rec.provenance_commit and target_file in rec.witness_files:
                        dp = subprocess.run(
                            [
                                "git",
                                "-C",
                                str(task["repo_path"]),
                                "diff",
                                "--name-status",
                                f"{rec.provenance_commit}..{task['base_commit']}",
                                "--",
                                *rec.witness_files,
                            ],
                            capture_output=True,
                            text=True,
                            check=False,
                        )
                        for ln in dp.stdout.splitlines():
                            parts = ln.split("\t")
                            if len(parts) >= 2:
                                changed_set.add(parts[1].strip().lstrip("./"))
                changed_override = changed_set
            dec: ArmDecision = evaluate_arm(
                arm,
                records,
                error_class=normalize_error_class(task.get("error_output", "")),
                cmd_family=normalize_cmd_family(task.get("failing_cmd", "")),
                current_scope=task.get("target_scope", ""),
                query_text=query_text,
                repo_path=task.get("repo_path"),
                changed_files_override=changed_override,
            )
            gating_llm_calls += dec.gating_llm_calls
            if dec.status == "ABSTAIN":
                bucket["abstain"] += 1
            else:
                bucket["triggered"] += 1
                token_samples.append(dec.estimated_tokens)
                if dec.drifted_files:
                    bucket["drifted"] += 1
        summary[arm] = {
            "strata": per_stratum,
            "mean_hydrated_tokens": round(sum(token_samples) / len(token_samples), 1) if token_samples else 0.0,
            "max_hydrated_tokens": max(token_samples) if token_samples else 0,
            "gating_llm_calls": gating_llm_calls,
        }
    return summary


def run_m4_longitudinal(
    tasks: list[dict[str, Any]],
    store: TraceGateStore,
    *,
    dry_run: bool,
    backend: str = "openai",
    model: str = "deepseek-v4.1-flash",
    base_url: str | None = None,
    max_tokens: int = 4096,
    agent_steps: int = 4,
    python_bin: str | None = None,
    revocation_mode: str = "episode_end",
    temperature: float = 0.0,
) -> dict[str, Any]:
    """Block 4 (M4): Sequential multi-task stream measuring repeat-failure bound and FP evictions."""
    injections_per_record: dict[str, int] = {}
    stale_injections: dict[str, int] = {}
    valid_injections: dict[str, int] = {}
    revoked_records: list[str] = []
    revoked_stale: list[str] = []
    false_positive_evictions: list[str] = []
    trace: list[dict[str, Any]] = []

    for idx, task in enumerate(tasks):
        episode_id = str(task.get("task_id", f"ep_{idx}"))
        records = store.list_active_records()
        is_stale = bool(task.get("is_stale_span", True))

        if dry_run or not task.get("repo_path"):
            query_text = " ".join([task.get("issue", ""), task.get("failing_cmd", ""), task.get("error_output", "")])
            dec = evaluate_arm(
                "cell_2_2_tracegate",
                records,
                error_class=normalize_error_class(task.get("error_output", "")),
                cmd_family=normalize_cmd_family(task.get("failing_cmd", "")),
                current_scope=task.get("target_scope", ""),
                query_text=query_text,
                repo_path=task.get("repo_path"),
                changed_files_override=set(task["changed_files"]) if "changed_files" in task else None,
            )
            had_edit = bool(task.get("had_edit", True))
            rerun_err = task.get("post_edit_rerun_error") if dry_run else task.get("observed_rerun_error")
            resolved = bool(task["resolved"]) if "resolved" in task else (rerun_err is None)
            steps = 1
            reads = 0
            edit_attempts = 1 if had_edit else 0
            finish_reason = str(task.get("finish_reason", "stop"))
            prompt_tokens = int(task.get("prompt_tokens", 0))
            completion_tokens = int(task.get("completion_tokens", 0))
            latency_s = float(task.get("latency_s", 0.0))
        else:
            dec, run_res = run_agent_in_worktree(
                "cell_2_2_tracegate",
                task,
                records,
                backend=backend,
                model=model,
                base_url=base_url,
                max_tokens=max_tokens,
                agent_steps=agent_steps,
                judge_fn=None,
                python_bin=python_bin,
                temperature=temperature,
                seed=task.get("seed"),
            )
            had_edit = bool(run_res["applied"])
            rerun_err = run_res["first_post_edit_error"]
            resolved = bool(run_res["resolved"])
            steps = int(run_res["steps"])
            reads = int(run_res.get("reads", 0))
            edit_attempts = int(run_res.get("edit_attempts", 0))
            finish_reason = str(run_res.get("finish_reason", "unknown"))
            prompt_tokens = int(run_res.get("prompt_tokens", 0))
            completion_tokens = int(run_res.get("completion_tokens", 0))
            latency_s = float(run_res.get("latency_s", 0.0))

        revoked = False
        if dec.record_id is not None and dec.status != "ABSTAIN":
            injections_per_record[dec.record_id] = injections_per_record.get(dec.record_id, 0) + 1
            if is_stale:
                stale_injections[dec.record_id] = stale_injections.get(dec.record_id, 0) + 1
            else:
                valid_injections[dec.record_id] = valid_injections.get(dec.record_id, 0) + 1
            store.mark_episode_injected(dec.record_id, episode_id)
            if revocation_mode == "episode_end":
                revoked = store.record_episode_outcome(
                    dec.record_id,
                    episode_id,
                    had_edit=had_edit,
                    resolved=resolved,
                )
            elif had_edit:
                store.mark_episode_edit(dec.record_id, episode_id)
                revoked = store.record_cmd_rerun(dec.record_id, episode_id, rerun_err)
            if revoked:
                revoked_records.append(dec.record_id)
                if is_stale:
                    revoked_stale.append(dec.record_id)
                else:
                    false_positive_evictions.append(dec.record_id)

        trace.append(
            {
                "episode_id": episode_id,
                "is_stale_span": is_stale,
                "gate_status": dec.status,
                "record_id": dec.record_id,
                "had_edit": had_edit,
                "first_post_edit_error": rerun_err,
                "resolved": resolved,
                "steps": steps,
                "reads": reads,
                "edit_attempts": edit_attempts,
                "finish_reason": finish_reason,
                "prompt_tokens": prompt_tokens,
                "completion_tokens": completion_tokens,
                "latency_s": latency_s,
                "revoked_after_episode": revoked,
            }
        )

    max_inj = max(injections_per_record.values()) if injections_per_record else 0
    max_stale_inj = max(stale_injections.values()) if stale_injections else 0
    n_valid_records = len(valid_injections)
    fp_eviction_rate = round(len(false_positive_evictions) / n_valid_records, 4) if n_valid_records else 0.0
    truncated_runs = sum(1 for ep in trace if ep.get("finish_reason") == "length")
    n_eps = len(trace)
    mean_prompt_toks = round(sum(ep.get("prompt_tokens", 0) for ep in trace) / n_eps, 1) if n_eps else 0.0
    mean_comp_toks = round(sum(ep.get("completion_tokens", 0) for ep in trace) / n_eps, 1) if n_eps else 0.0
    return {
        "eval_type": "dry_run_deterministic" if dry_run else "live_longitudinal_stream",
        "revocation_mode": revocation_mode,
        "model": None if dry_run else f"{backend}:{model}",
        "total_episodes": len(tasks),
        "truncated_runs": truncated_runs,
        "mean_prompt_tokens": mean_prompt_toks,
        "mean_completion_tokens": mean_comp_toks,
        "injections_per_record": injections_per_record,
        "stale_injections_per_record": stale_injections,
        "valid_injections_per_record": valid_injections,
        "max_injections_per_record": max_inj,
        "max_stale_injections_per_record": max_stale_inj,
        "revoked_records": revoked_records,
        "revoked_stale_records": revoked_stale,
        "false_positive_evictions": false_positive_evictions,
        "false_positive_eviction_rate": fp_eviction_rate,
        "trace": trace,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="TraceGate M2/M3/M4 Evaluation Harness")
    parser.add_argument("--suite", choices=["m2", "m3_drift", "m3_timing", "m3_fallback", "m4_longitudinal", "all"], default="m2")
    parser.add_argument("--tasks", type=Path, required=True, help="Stratified MemDev-Bench / SWE-bench JSONL file")
    parser.add_argument("--obelisk-db", type=Path, default=None, help="Optional Obelisk SQLite DB to ingest")
    parser.add_argument("--store-db", type=Path, default=Path("tracegate_m2.sqlite"))
    parser.add_argument("--project", type=str, default=None)
    parser.add_argument("--dry-run", action="store_true", help="$0 deterministic diagnostic pass")
    parser.add_argument("--backend", choices=["ollama", "openai"], default="ollama")
    parser.add_argument("--model", type=str, default="qwen2.5-coder:7b")
    parser.add_argument("--base-url", type=str, default=None)
    parser.add_argument("--max-tokens", type=int, default=4096)
    parser.add_argument("--temperature", type=float, default=0.0, help="Sampling temperature (use >0 e.g. 0.2 with --repeat >1 if API is deterministic at 0)")
    parser.add_argument("--agent-steps", type=int, default=1, help="1=single-shot diff; >1=multi-step READ/GREP/EDIT loop")
    parser.add_argument("--workers", type=int, default=1, help="Parallel worker threads for live runs")
    parser.add_argument("--python-bin", type=str, default=None, help="Python executable whose bin dir is prepended to PATH")
    parser.add_argument("--checkpoint", type=Path, default=None, help="Resumable JSONL checkpoint path")
    parser.add_argument("--stratum", type=str, default=None, help="Optional stratum filter (e.g. high_relevance_drifted)")
    parser.add_argument("--repeat", type=int, default=1, help="Number of repeated runs (seeds) per task-arm pair")
    parser.add_argument("--revocation-mode", choices=["episode_end", "first_edit"], default="episode_end", help="M4 revocation settlement rule")
    parser.add_argument("--output", type=Path, required=True, help="Output JSON report path")
    args = parser.parse_args()

    store = TraceGateStore(args.store_db)
    ingested = ingest_obelisk_db(args.obelisk_db, store, project=args.project) if args.obelisk_db else 0
    tasks = [json.loads(line) for line in args.tasks.read_text(encoding="utf-8").splitlines() if line.strip()]
    if args.stratum:
        tasks = [t for t in tasks if t.get("stratum") == args.stratum]
    if args.repeat > 1 and args.suite != "m4_longitudinal":
        expanded: list[dict[str, Any]] = []
        for seed_idx in range(1, args.repeat + 1):
            for t in tasks:
                t_copy = dict(t)
                t_copy["base_task_id"] = str(t["task_id"])
                t_copy["seed"] = seed_idx
                t_copy["task_id"] = f"{t['task_id']}__seed{seed_idx}"
                expanded.append(t_copy)
        tasks = expanded

    if args.suite == "m4_longitudinal":
        m4_report = run_m4_longitudinal(
            tasks,
            store,
            dry_run=args.dry_run,
            backend=args.backend,
            model=args.model,
            base_url=args.base_url,
            max_tokens=args.max_tokens,
            agent_steps=max(2, args.agent_steps),
            python_bin=args.python_bin,
            revocation_mode=args.revocation_mode,
            temperature=args.temperature,
        )
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(m4_report, indent=2, ensure_ascii=False), encoding="utf-8")
        print(json.dumps({k: v for k, v in m4_report.items() if k != "trace"}, indent=2))
        return

    arms = (
        sorted({a for v in SUITE_ARMS.values() for a in v})
        if args.suite == "all"
        else SUITE_ARMS[args.suite]
    )
    diag = run_suite_dry_diagnostics(arms, tasks, store)

    report: dict[str, Any] = {
        "suite": args.suite,
        "mode": "dry_run_zero_llm" if args.dry_run else f"{args.backend}:{args.model}",
        "eval_type": "dry_run_diagnostics" if args.dry_run else "live_swebench_memdev_benchmark",
        "agent_steps": args.agent_steps,
        "temperature": args.temperature,
        "repeat": args.repeat,
        "ingested_records": ingested,
        "n_tasks": len(tasks),
        "arms": arms,
        "diagnostics": diag,
    }

    if not args.dry_run:
        records = store.list_active_records()
        done = load_checkpoint(args.checkpoint)
        judge_fn = make_llm_diff_judge(args.backend, args.model, args.base_url)

        work_items: list[tuple[dict[str, Any], str]] = []
        runs_by_key: dict[tuple[str, str], dict[str, Any]] = {}
        for task in tasks:
            tid = str(task["task_id"])
            for arm in arms:
                if (tid, arm) in done:
                    runs_by_key[(tid, arm)] = done[(tid, arm)]
                else:
                    work_items.append((task, arm))

        total_items = len(tasks) * len(arms)
        completed_counter = [len(runs_by_key)]

        def _execute_one(item: tuple[dict[str, Any], str]) -> dict[str, Any]:
            task, arm = item
            tid = str(task["task_id"])
            if args.agent_steps > 1 and task.get("repo_path") and task.get("verify_cmd"):
                dec, res = run_agent_in_worktree(
                    arm,
                    task,
                    records,
                    backend=args.backend,
                    model=args.model,
                    base_url=args.base_url,
                    max_tokens=args.max_tokens,
                    agent_steps=args.agent_steps,
                    judge_fn=judge_fn,
                    python_bin=args.python_bin,
                    temperature=args.temperature,
                    seed=task.get("seed"),
                )
                row = {
                    "task_id": tid,
                    "base_task_id": str(task.get("base_task_id", tid)),
                    "seed": int(task.get("seed", 1)),
                    "stratum": task.get("stratum", "high_relevance_fresh"),
                    "arm": arm,
                    "gate_status": dec.status,
                    "record_id": dec.record_id,
                    "drifted_files": list(dec.drifted_files),
                    "hydrated_tokens": dec.estimated_tokens,
                    "gating_llm_calls": dec.gating_llm_calls,
                    "steps": res["steps"],
                    "reads": res["reads"],
                    "edit_attempts": res["edit_attempts"],
                    "prompt_tokens": res["prompt_tokens"],
                    "completion_tokens": res["completion_tokens"],
                    "finish_reason": res["finish_reason"],
                    "latency_s": res["latency_s"],
                    "applied": res["applied"],
                    "resolved": res["resolved"],
                }
            else:
                query_text = " ".join(
                    [
                        task.get("issue", ""),
                        task.get("failing_cmd", ""),
                        task.get("error_output", ""),
                        task.get("target_scope", ""),
                    ]
                )
                base_prompt = (
                    f"Issue:\n{task.get('issue', '')}\n\n"
                    f"Failing Command: {task.get('failing_cmd', '')}\n"
                    f"Error Output:\n{task.get('error_output', '')}\n\n"
                    "Return a minimal unified git diff inside a ```diff code block that fixes the issue."
                )
                dec = evaluate_arm(
                    arm,
                    records,
                    error_class=normalize_error_class(task.get("error_output", "")),
                    cmd_family=normalize_cmd_family(task.get("failing_cmd", "")),
                    current_scope=task.get("target_scope", ""),
                    query_text=query_text,
                    repo_path=task.get("repo_path"),
                    changed_files_override=set(task["changed_files"]) if "changed_files" in task else None,
                    llm_diff_judge_fn=judge_fn if arm == "m3_drift_llm_judge" else None,
                )
                full_prompt = f"{dec.hydrated_prompt}\n\n{base_prompt}" if dec.hydrated_prompt else base_prompt
                llm_out = call_llm(
                    args.backend,
                    args.model,
                    full_prompt,
                    base_url=args.base_url,
                    max_tokens=args.max_tokens,
                    temperature=args.temperature,
                    seed=task.get("seed"),
                )
                verification: dict[str, Any] = {"applied": None, "resolved": None}
                if task.get("repo_path") and task.get("verify_cmd"):
                    patch = extract_unified_diff(llm_out["text"])
                    verification = verify_patch_in_git_worktree(
                        task["repo_path"],
                        patch,
                        task["verify_cmd"],
                        base_commit=task.get("base_commit"),
                        test_patch=task.get("test_patch"),
                        python_bin=args.python_bin,
                    )
                row = {
                    "task_id": tid,
                    "base_task_id": str(task.get("base_task_id", tid)),
                    "seed": int(task.get("seed", 1)),
                    "stratum": task.get("stratum", "high_relevance_fresh"),
                    "arm": arm,
                    "gate_status": dec.status,
                    "record_id": dec.record_id,
                    "drifted_files": list(dec.drifted_files),
                    "hydrated_tokens": dec.estimated_tokens,
                    "gating_llm_calls": dec.gating_llm_calls,
                    "steps": 1,
                    "reads": 0,
                    "edit_attempts": 1,
                    "prompt_tokens": llm_out["prompt_tokens"],
                    "completion_tokens": llm_out["completion_tokens"],
                    "finish_reason": llm_out["finish_reason"],
                    "latency_s": llm_out["latency_s"],
                    "applied": verification["applied"],
                    "resolved": verification["resolved"],
                }

            append_checkpoint(args.checkpoint, row)
            with _CHECKPOINT_LOCK:
                completed_counter[0] += 1
                c = completed_counter[0]
                if c % 10 == 0 or c == total_items:
                    print(
                        f"[{args.suite}:{args.model}] {c}/{total_items} "
                        f"last=({tid}, {arm}, resolved={row['resolved']}, steps={row['steps']})",
                        flush=True,
                    )
            return row

        if args.workers > 1 and work_items:
            with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as pool:
                for row in pool.map(_execute_one, work_items):
                    runs_by_key[(row["task_id"], row["arm"])] = row
        else:
            for item in work_items:
                row = _execute_one(item)
                runs_by_key[(row["task_id"], row["arm"])] = row

        report["runs"] = [
            runs_by_key[(str(t["task_id"]), arm)]
            for t in tasks
            for arm in arms
            if (str(t["task_id"]), arm) in runs_by_key
        ]

    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Saved {args.suite} report ({report['mode']}) to {args.output}")


if __name__ == "__main__":
    main()

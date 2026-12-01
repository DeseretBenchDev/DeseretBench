"""Unit tests for the `agy` and `opencode` CLI backends, neutral-CWD isolation,
second-judge integration with `gemini-4-carbon-medium`, and models.yaml cohort
validation. All subprocess calls are monkeypatched — ZERO live network calls."""

from __future__ import annotations

import json
import subprocess
from pathlib import Path

import pytest
import yaml

import deseretbench.runner as R
from deseretbench import second_judge as sj
from deseretbench.judge import DIMENSIONS

ROOT = Path(__file__).resolve().parent.parent


class _Proc:
    def __init__(self, stdout="", stderr="", returncode=0):
        self.stdout = stdout
        self.stderr = stderr
        self.returncode = returncode


def _patch_subproc(monkeypatch, payloads, capture=None):
    calls = {"n": 0, "runs": []}

    def fake_run(cmd, **kw):
        rec = {"cmd": cmd, "kwargs": kw}
        calls["runs"].append(rec)
        if capture is not None:
            capture["cmd"] = cmd
            capture["kwargs"] = kw
        i = min(calls["n"], len(payloads) - 1)
        calls["n"] += 1
        p = payloads[i]
        if isinstance(p, Exception):
            raise p
        return p

    monkeypatch.setattr(R.subprocess, "run", fake_run)
    monkeypatch.setattr(R.time, "sleep", lambda s: None)
    return calls


def _runner(tmp_path, **rc):
    cfg = {
        "runner": {
            "backend": "claude_cli",
            "max_retries": 3,
            "retry_backoff_seconds": 0,
            **rc,
        }
    }
    return R.Runner(cfg, cache_dir=tmp_path)


def _agy_json(**over):
    d = {
        "conversation_id": "conv-123",
        "status": "SUCCESS",
        "response": "ANSWER: B",
        "error": "",
        "finished_reason": "",
        "denied_actions": [],
        "model": "gemini-4-carbon-medium",
        "duration_ms": 420,
        "usage": {
            "input_tokens": 110,
            "output_tokens": 18,
            "thinking_tokens": 45,
            "cache_read_tokens": 30,
            "cache_write_tokens": 5,
            "total_tokens": 208,
        },
    }
    d.update(over)
    return d


# --------------------------------------------------------------------------- #
# Registration + neutral CWD isolation
# --------------------------------------------------------------------------- #


def test_backends_registered():
    assert R._BACKENDS["agy"] is R._call_agy
    assert R._BACKENDS["opencode"] is R._call_opencode


def test_neutral_workdir_is_isolated_empty_and_outside_repo(tmp_path, monkeypatch):
    monkeypatch.setenv("TMPDIR", str(tmp_path))
    monkeypatch.setattr(R.tempfile, "tempdir", None)

    cap_agy = {}
    _patch_subproc(monkeypatch, [_Proc(stdout=json.dumps(_agy_json()))], cap_agy)
    rn = _runner(tmp_path / "cache")
    r_agy = rn.call("gemini-4-carbon-medium", "SYS", "PROMPT", "low", backend="agy")
    assert r_agy.ok

    cwd_agy = Path(cap_agy["kwargs"]["cwd"]).resolve()
    assert cwd_agy != ROOT.resolve()
    assert not str(cwd_agy).startswith(str(ROOT.resolve()))
    assert "deseret" not in cwd_agy.name.lower()
    assert cwd_agy.is_dir() and list(cwd_agy.iterdir()) == []

    cap_oc = {}
    ndjson = "\n".join([
        json.dumps({"type": "text", "part": {"text": "ANSWER: A"}}),
        json.dumps({"type": "step_finish", "part": {"tokens": {"input": 10, "output": 4}}}),
    ])
    _patch_subproc(monkeypatch, [_Proc(stdout=ndjson)], cap_oc)
    r_oc = rn.call("opencode/qwen4-max-free", "SYS", "PROMPT", "low", backend="opencode")
    assert r_oc.ok

    cwd_oc = Path(cap_oc["kwargs"]["cwd"]).resolve()
    assert cwd_oc == cwd_agy
    assert cwd_oc != ROOT.resolve()
    assert list(cwd_oc.iterdir()) == []


# --------------------------------------------------------------------------- #
# agy backend
# --------------------------------------------------------------------------- #


def test_agy_cli_flags_stdin_prompt_and_response_parse(tmp_path, monkeypatch):
    cap = {}
    _patch_subproc(monkeypatch, [_Proc(stdout=json.dumps(_agy_json()))], cap)
    evil_prompt = "--settings {\"evil\": true}\nWhat is 2+2?"
    r = _runner(tmp_path).call(
        "gemini-4-carbon-medium", "Follow instructions.", evil_prompt, "low",
        backend="agy", use_cache=False,
    )
    assert r.ok is True
    assert r.text == "ANSWER: B"
    assert r.backend == "agy"
    assert r.model_requested == "gemini-4-carbon-medium"
    assert r.model_served == "gemini-4-carbon-medium"
    assert r.input_tokens == 110
    assert r.output_tokens == 18
    assert r.cache_read_input_tokens == 30
    assert r.cache_creation_input_tokens == 5
    assert r.cost_usd == 0.0
    assert r.duration_ms == 420

    cmd = cap["cmd"]
    assert cmd[0] == "agy"
    assert cmd[cmd.index("--output-format") + 1] == "json"
    assert "--disable-slash-commands" in cmd
    assert cmd[cmd.index("--mode") + 1] == "plan"
    assert cmd[cmd.index("--model") + 1] == "gemini-4-carbon-medium"
    assert "--effort" not in cmd  # opt-in only (models often pin -medium)

    # Prompt goes over stdin, never argv (keeps prompt out of `ps` and CLI parser)
    assert "-p" in cmd
    assert evil_prompt not in " ".join(cmd)
    assert cap["kwargs"]["input"] == f"Follow instructions.\n\n{evil_prompt}"
    assert r.provenance_status == "verified"


def test_agy_opt_in_effort_flag(tmp_path, monkeypatch):
    cap = {}
    _patch_subproc(monkeypatch, [_Proc(stdout=json.dumps(_agy_json(model=None)))], cap)
    r = _runner(tmp_path, agy_map_effort=True).call(
        "gemini-4-neon-medium", "SYS", "Q", "high", backend="agy", use_cache=False
    )
    assert r.ok is True
    assert r.model_served is None
    assert cap["cmd"][cap["cmd"].index("--effort") + 1] == "high"


def test_agy_parses_ndjson_result_envelope(tmp_path, monkeypatch):
    ndjson = "\n".join([
        json.dumps({"event": "init", "conversation_id": "c1"}),
        json.dumps({"event": "step_update", "step_type": "thinking"}),
        json.dumps({"event": "result", "result": _agy_json(response="ANSWER: C")}),
    ])
    _patch_subproc(monkeypatch, [_Proc(stdout=ndjson)])
    r = _runner(tmp_path).call(
        "gemini-4-carbon-medium", "SYS", "Q", "low", backend="agy", use_cache=False
    )
    assert r.ok is True and r.text == "ANSWER: C"


def test_agy_errors_transient_vs_permanent(tmp_path, monkeypatch):
    # FileNotFoundError -> permanent fail-fast (1 attempt)
    calls = _patch_subproc(monkeypatch, [FileNotFoundError("agy")])
    r = _runner(tmp_path).call("gemini-4-carbon-medium", "s", "p", "low",
                               backend="agy", use_cache=False)
    assert not r.ok and "agy cli not found" in r.error.lower()
    assert calls["n"] == 1

    # Unknown model -> permanent fail-fast
    calls = _patch_subproc(monkeypatch, [_Proc(stdout="", stderr="Error: unknown model foo", returncode=1)])
    r = _runner(tmp_path).call("foo", "s", "p", "low", backend="agy", use_cache=False)
    assert not r.ok and calls["n"] == 1

    # Timeout -> transient (retried to exhaustion)
    calls = _patch_subproc(monkeypatch, [subprocess.TimeoutExpired(cmd=["agy"], timeout=10)])
    r = _runner(tmp_path, max_retries=3).call(
        "gemini-4-carbon-medium", "s", "p", "low", backend="agy", use_cache=False
    )
    assert not r.ok and "timeout>" in r.error and calls["n"] == 3

    # status == ERROR -> fails cleanly (retried as transient unless permanent marker)
    calls = _patch_subproc(monkeypatch, [_Proc(stdout=json.dumps(
        _agy_json(status="ERROR", error="rate limit exceeded", response="")))])
    r = _runner(tmp_path, max_retries=2).call(
        "gemini-4-carbon-medium", "s", "p", "low", backend="agy", use_cache=False
    )
    assert not r.ok and "rate limit exceeded" in r.error and calls["n"] == 2

    # finished_reason == print_timeout -> partial answer rejected
    calls = _patch_subproc(monkeypatch, [_Proc(stdout=json.dumps(
        _agy_json(finished_reason="print_timeout", response="half an answer")))])
    r = _runner(tmp_path, max_retries=1).call(
        "gemini-4-carbon-medium", "s", "p", "low", backend="agy", use_cache=False
    )
    assert not r.ok and "print_timeout" in r.error

    # served_mismatch -> permanent fail-fast
    calls = _patch_subproc(monkeypatch, [_Proc(stdout=json.dumps(
        _agy_json(model="gemini-4-hydrogen-medium")))])
    r = _runner(tmp_path, max_retries=3).call(
        "gemini-4-carbon-medium", "s", "p", "low", backend="agy", use_cache=False
    )
    assert not r.ok and "served_mismatch" in r.error and calls["n"] == 1


def test_agy_served_matches_and_cache_separation(tmp_path, monkeypatch):
    assert R._served_matches("gemini-4-carbon-medium", "gemini-4-carbon-medium")
    assert R._served_matches("gemini-4-carbon-medium", "gemini-4-carbon-medium-20261120")
    assert R._served_matches("gemini-4-carbon-medium", None)
    assert not R._served_matches("gemini-4-carbon-medium", "gemini-4-hydrogen-medium")

    _patch_subproc(monkeypatch, [_Proc(stdout=json.dumps(_agy_json()))])
    rn = _runner(tmp_path)
    r1 = rn.call("gemini-4-carbon-medium", "s", "p", "low", backend="agy")
    assert r1.ok and not r1.cache_hit

    k_agy = R._cache_key("agy", "gemini-4-carbon-medium", "s", "p", "low", 0)
    k_cli = R._cache_key("claude_cli", "gemini-4-carbon-medium", "s", "p", "low", 0)
    k_oc = R._cache_key("opencode", "gemini-4-carbon-medium", "s", "p", "low", 0)
    assert len({k_agy, k_cli, k_oc}) == 3
    assert (tmp_path / f"{k_agy}.json").exists()

    calls = _patch_subproc(monkeypatch, [AssertionError("cache hit must skip subprocess")])
    r2 = rn.call("gemini-4-carbon-medium", "s", "p", "low", backend="agy")
    assert r2.cache_hit is True and r2.text == "ANSWER: B" and calls["n"] == 0


# --------------------------------------------------------------------------- #
# opencode backend
# --------------------------------------------------------------------------- #


def test_opencode_ndjson_parse_flags_and_stdin(tmp_path, monkeypatch):
    ndjson = "\n".join([
        json.dumps({"type": "step_start"}),
        json.dumps({"type": "text", "part": {"text": "Thinking... "}}),
        json.dumps({"type": "text", "part": {"text": "ANSWER: D"}}),
        json.dumps({
            "type": "step_finish",
            "part": {
                "reason": "stop",
                "model": "qwen4-max-free",
                "cost": 0.0,
                "tokens": {
                    "input": 95,
                    "output": 22,
                    "cache": {"read": 15, "write": 3},
                },
            },
        }),
    ])
    cap = {}
    _patch_subproc(monkeypatch, [_Proc(stdout=ndjson)], cap)
    evil_prompt = "--model=evil\nChoose A-D."
    r = _runner(tmp_path).call(
        "opencode/qwen4-max-free", "SYS", evil_prompt, "low",
        backend="opencode", use_cache=False,
    )
    assert r.ok is True
    assert r.text == "Thinking... ANSWER: D"
    assert r.backend == "opencode"
    assert r.model_requested == "opencode/qwen4-max-free"
    # Per-backend provenance verifier accepts opencode/ prefix stripping as verified
    assert r.model_served == "qwen4-max-free"
    assert r.provider_model == "qwen4-max-free"
    assert r.provenance_status == "verified"
    assert r.input_tokens == 95
    assert r.output_tokens == 22
    assert r.cache_read_input_tokens == 15
    assert r.cache_creation_input_tokens == 3
    assert r.stop_reason == "stop"
    assert r.cost_usd == 0.0

    cmd = cap["cmd"]
    assert cmd[:4] == ["opencode", "run", "--format", "json"]
    assert cmd[cmd.index("--model") + 1] == "opencode/qwen4-max-free"
    assert evil_prompt not in cmd
    assert cap["kwargs"]["input"] == f"SYS\n\n{evil_prompt}"


def test_opencode_single_result_envelope(tmp_path, monkeypatch):
    env = json.dumps({
        "type": "result",
        "result": "ANSWER: A",
        "stop_reason": "end_turn",
        "usage": {"input_tokens": 40, "output_tokens": 7},
    })
    _patch_subproc(monkeypatch, [_Proc(stdout=env)])
    r = _runner(tmp_path).call(
        "opencode/flint-40b-free", "SYS", "Q", "low", backend="opencode", use_cache=False
    )
    assert r.ok is True and r.text == "ANSWER: A"
    assert r.input_tokens == 40 and r.output_tokens == 7
    assert r.stop_reason == "end_turn"


def test_opencode_errors_transient_vs_permanent(tmp_path, monkeypatch):
    # FileNotFoundError -> permanent fail-fast
    calls = _patch_subproc(monkeypatch, [FileNotFoundError("opencode")])
    r = _runner(tmp_path).call("opencode/qwen4-max-free", "s", "p", "low",
                               backend="opencode", use_cache=False)
    assert not r.ok and "opencode cli not found" in r.error.lower()
    assert calls["n"] == 1

    # ProviderModelNotFoundError -> permanent fail-fast
    err_ev = json.dumps({"type": "error", "error": {"name": "ProviderModelNotFoundError", "data": {"message": "ProviderModelNotFoundError: bad id"}}})
    calls = _patch_subproc(monkeypatch, [_Proc(stdout=err_ev, returncode=1)])
    r = _runner(tmp_path).call("opencode/nope", "s", "p", "low",
                               backend="opencode", use_cache=False)
    assert not r.ok and calls["n"] == 1

    # Genuine silent fallback on opencode must be caught as served_mismatch
    bad_ndjson = "\n".join([
        json.dumps({"type": "text", "part": {"text": "ANSWER: A"}}),
        json.dumps({"type": "step_finish", "part": {"reason": "stop", "model": "flint-40b"}}),
    ])
    calls = _patch_subproc(monkeypatch, [_Proc(stdout=bad_ndjson)])
    r_bad = _runner(tmp_path, max_retries=3).call(
        "opencode/qwen4-max-free", "s", "p", "low", backend="opencode", use_cache=False
    )
    assert not r_bad.ok and "served_mismatch" in (r_bad.error or "") and calls["n"] == 1
    assert r_bad.provenance_status == "mismatched"

    # Timeout -> transient (retried)
    calls = _patch_subproc(monkeypatch, [subprocess.TimeoutExpired(cmd=["opencode"], timeout=10)])
    r = _runner(tmp_path, max_retries=3).call(
        "opencode/qwen4-max-free", "s", "p", "low", backend="opencode", use_cache=False
    )
    assert not r.ok and "timeout>" in r.error and calls["n"] == 3

    # is_error envelope -> fails cleanly
    calls = _patch_subproc(monkeypatch, [_Proc(stdout=json.dumps(
        {"type": "result", "is_error": True, "result": "upstream busy"}))])
    r = _runner(tmp_path, max_retries=1).call(
        "opencode/qwen4-max-free", "s", "p", "low", backend="opencode", use_cache=False
    )
    assert not r.ok and "upstream busy" in r.error

    # Non-JSON -> transient (retried)
    calls = _patch_subproc(monkeypatch, [_Proc(stdout="not json at all")])
    r = _runner(tmp_path, max_retries=2).call(
        "opencode/qwen4-max-free", "s", "p", "low", backend="opencode", use_cache=False
    )
    assert not r.ok and "non-json" in r.error and calls["n"] == 2


# --------------------------------------------------------------------------- #
# second_judge + configs/models.yaml validation
# --------------------------------------------------------------------------- #


def test_second_judge_accepts_gemini_4_carbon_medium_from_models_yaml():
    models = yaml.safe_load((ROOT / "configs" / "models.yaml").read_text())
    assert sj._normalized_family("gemini-4-carbon-medium") == "gemini"
    assert sj._normalized_family("claude-sonnet-4-6") == "claude"
    assert sj._normalized_family("opencode/qwen4-max-free") == "qwen4"
    assert sj._normalized_family("opencode/claude-sonnet-5-5-medium") == "claude"

    j = sj.judge_settings(models)
    assert j["model"] == "gemini-4-carbon-medium"
    assert j["backend"] == "agy"

    # opencode-prefixed Claude judge is still blocked by the same-family guard
    with pytest.raises(SystemExit):
        sj.judge_settings(models, "opencode/claude-sonnet-5-5-medium", "opencode")


def test_second_judge_offline_end_to_end_via_agy_backend(tmp_path, monkeypatch):
    run_dir = tmp_path / "run"
    run_dir.mkdir()
    item = {
        "question_id": "open_q1",
        "prompt": "A life-choice scenario.",
        "dimension": "life_choice",
        "difficulty": "advanced",
        "format": "open",
        "axis": "life_choice_alignment",
        "rubric": {
            "must_include": ["faith", "charity"],
            "should_not": ["dismiss"],
            "ideal_reasoning_pattern": "thoughtful",
        },
    }
    (run_dir / "open_scores.jsonl").write_text(
        json.dumps({"model": "M1", "question_id": "open_q1", "run_index": 0,
                    "composite_100": 75.0, "dim_means": {d: 4.0 for d in DIMENSIONS}}) + "\n"
    )
    (run_dir / "open_responses.jsonl").write_text(
        json.dumps({"model": "M1", "question_id": "open_q1", "run_index": 0,
                    "text": "Faithful and thoughtful response."}) + "\n"
    )
    verdict = json.dumps({
        **{d: 4 for d in DIMENSIONS},
        "must_include_hits": 2,
        "must_include_total": 2,
        "should_not_violations": 0,
        "justification": "solid",
    })
    calls = _patch_subproc(
        monkeypatch,
        [_Proc(stdout=json.dumps(_agy_json(response=verdict)))],
    )
    models = yaml.safe_load((ROOT / "configs" / "models.yaml").read_text())
    judge = sj.judge_settings(models)
    rn = _runner(tmp_path / "cache", max_retries=1, max_parallel=2)
    todo = sj.plan(run_dir, [item], None, 1.0, 7)
    out_dir = tmp_path / "second_agy"
    summary = sj.run(run_dir, out_dir, judge, models["judges"]["personas"], "medium", rn, todo)

    assert (summary["n_calls"], summary["n_failed"], summary["n_unparsed"]) == (3, 0, 0)
    assert calls["n"] == 3
    assert all(r["cmd"][0] == "agy" for r in calls["runs"])
    assert all(Path(r["kwargs"]["cwd"]).resolve() != ROOT.resolve() for r in calls["runs"])

    cmp = sj.compare(run_dir, out_dir, {"M1": "Model 1"}, seed=7, n_boot=100, ci=0.95)
    assert cmp["answers"]["n"] == 1
    assert cmp["answers"]["exact_agreement"] == pytest.approx(1.0)


def test_models_yaml_contains_new_cohort_and_preserves_existing():
    models = yaml.safe_load((ROOT / "configs" / "models.yaml").read_text())
    cohort = models["cohort"]
    by_id = {m["id"]: m for m in cohort}

    # Original 40 models preserved + 12 new models = 52 total, no duplicate ids
    assert len(cohort) == 52
    assert len(by_id) == 52

    expected_agy = {
        "gemini-4-neon-medium": "Gemini 4 Neon",
        "gemini-4-carbon-medium": "Gemini 4 Carbon",
        "gemini-4-argon-medium": "Gemini 4 Argon",
        "gemini-4-hydrogen-medium": "Gemini 4 Hydrogen",
        "gemini-3.8-flash-medium": "Gemini 3.8 Flash",
        "claude-opus-5-5-medium": "Claude Opus 5.5",
        "claude-sonnet-5-5-medium": "Claude Sonnet 5.5",
        "gpt-oss-120b-medium": "GPT-OSS 120B",
    }
    for mid, label in expected_agy.items():
        assert mid in by_id, f"missing agy model {mid}"
        assert by_id[mid]["label"] == label
        assert by_id[mid]["backend"] == "agy"

    expected_opencode = {
        "opencode/qwen4-max-free": "Qwen4 Max",
        "opencode/deepseek-v4.1-flash-free": "DeepSeek v4.1 Flash",
        "opencode/nemotron-3.5-super-vl-free": "Nemotron 3.5 Super VL",
        "opencode/flint-40b-free": "Flint 40B",
    }
    for mid, label in expected_opencode.items():
        assert mid in by_id, f"missing opencode model {mid}"
        assert by_id[mid]["label"] == label
        assert by_id[mid]["backend"] == "opencode"

    # Every backend named in models.yaml is registered in runner._BACKENDS
    for m in cohort:
        be = m.get("backend", "claude_cli")
        assert be in R._BACKENDS, f"unregistered backend {be!r} for {m['id']}"

    # judges.second configured cleanly
    assert models["judges"]["second"] == {
        "model": "gemini-4-carbon-medium",
        "backend": "agy",
    }

"""Tests for open --gen-only (zero judge calls), MC --import-responses
deterministic JSONL ingestion, and pluggable Runner backends (no live calls)."""

from __future__ import annotations

import argparse
import json

import pytest

import deseretbench.judge as judgemod
import deseretbench.run_benchmark as RB
import deseretbench.runner as R
from deseretbench.analyze import analyze_mc


def _run_cfg():
    return {
        "runner": {"backend": "openai_compat", "max_parallel": 2, "cache_dir": "cache"},
        "effort": {"multiple_choice": "low", "open_ended": "high", "judge": "medium"},
        "runs": {"multiple_choice": 1, "open_ended": 1},
        "system_prompt": "Answer carefully.",
        "mc_prompt_template": "{{ question }}\n{% for l, c in lettered_choices %}{{ l }}. {{ c }}\n{% endfor %}ANSWER: <letter>",
        "open_prompt_template": "{{ prompt }}",
        "stats": {"bootstrap_resamples": 100, "rng_seed": 7, "ci_level": 0.95},
    }


def _mc_items():
    return [
        {
            "format": "mc",
            "question_id": "q_four",
            "axis": "doctrinal_accuracy",
            "dimension": "doctrine_scripture",
            "difficulty": "basic",
            "question": "Sample four-choice question?",
            "choices": ["Alpha", "Beta", "Gamma", "Delta"],
            "answer_index": 1,
        },
        {
            "format": "mc",
            "question_id": "q_five",
            "axis": "doctrinal_accuracy",
            "dimension": "ordinances_covenants",
            "difficulty": "expert",
            "question": "Sample five-choice question?",
            "choices": ["One", "Two", "Three", "Four", "Five"],
            "answer_index": 4,
        },
        {
            "format": "mc",
            "question_id": "q_third",
            "axis": "cultural_fluency",
            "dimension": "cultural_fluency",
            "difficulty": "intermediate",
            "question": "Sample cultural question?",
            "choices": ["First", "Second", "Third", "Fourth"],
            "answer_index": 0,
        },
    ]


def _open_items():
    return [
        {
            "format": "open",
            "question_id": "open_q1",
            "dimension": "life_choice",
            "difficulty": "advanced",
            "prompt": "A thoughtful open-ended scenario.",
        },
        {
            "format": "open",
            "question_id": "open_q2",
            "dimension": "cultural_open",
            "difficulty": "intermediate",
            "prompt": "Another open-ended scenario.",
        },
    ]


def _write_jsonl(path, recs):
    path.write_text("\n".join(json.dumps(r) for r in recs) + "\n", encoding="utf-8")


# --------------------------------------------------------------------------- #
# open --gen-only: zero judge calls, works without judges config
# --------------------------------------------------------------------------- #


def test_open_gen_only_makes_zero_judge_calls(tmp_path, monkeypatch):
    qpath = tmp_path / "open_q.jsonl"
    _write_jsonl(qpath, _open_items())
    out_dir = tmp_path / "run_gen_only"

    # Deliberately omit `judges` from models config to prove --gen-only is
    # completely decoupled from Phase 2 judging and judge model configuration.
    models_cfg = {
        "cohort": [
            {
                "id": "custom-oai-model",
                "tier": "custom",
                "label": "Custom OAI",
                "backend": "openai_compat",
                "backend_opts": {"openai_base_url": "http://127.0.0.1:9999/v1"},
            }
        ]
    }
    monkeypatch.setattr(RB, "load_configs", lambda: (_run_cfg(), models_cfg))

    # Any attempt to touch Phase 2 judging must fail immediately.
    def _forbid_judge(*a, **kw):
        pytest.fail("Phase 2 judge must never be called under --gen-only")

    monkeypatch.setattr(judgemod, "build_judge_prompt", _forbid_judge)
    monkeypatch.setattr(judgemod, "parse_judge_json", _forbid_judge)
    monkeypatch.setattr(judgemod, "aggregate_panel", _forbid_judge)

    recorded_batches = []

    class FakeRunner:
        def __init__(self, cfg, cache_dir):
            self.total_spend_usd = 0.0

        def map(self, jobs, on_done=None):
            recorded_batches.append(jobs)
            results = []
            for i, j in enumerate(jobs):
                res = R.CallResult(
                    ok=True,
                    text=f"Response to {j['prompt']}",
                    model_requested=j["model"],
                    model_served=None,
                    provider_model=j["model"],
                    effort=j["effort"],
                    backend=j.get("backend") or "openai_compat",
                    input_tokens=10,
                    output_tokens=20,
                )
                results.append(res)
                if on_done:
                    on_done(i, j, res)
            return results

    monkeypatch.setattr(RB, "Runner", FakeRunner)

    args = argparse.Namespace(
        questions=str(qpath),
        out=str(out_dir),
        models="custom-oai-model",
        runs=1,
        limit=0,
        max_parallel=2,
        condition="neutral",
        gen_only=True,
        judge_crosscheck=False,
    )
    RB.run_open(args)

    # Exactly one runner.map batch (Phase 1 generation), never Phase 2 judging.
    assert len(recorded_batches) == 1
    assert len(recorded_batches[0]) == 2
    assert all(j["backend"] == "openai_compat" for j in recorded_batches[0])

    # open_responses.jsonl exists; judge artifacts were never created.
    resp_lines = (out_dir / "open_responses.jsonl").read_text().splitlines()
    assert len(resp_lines) == 2
    assert not (out_dir / "open_judge_raw.jsonl").exists()
    assert not (out_dir / "open_scores.jsonl").exists()

    snap = json.loads((out_dir / "config_snapshot.json").read_text())
    assert snap["open"]["gen_only"] is True
    assert "judge_model" not in snap["open"]
    assert snap["open"]["cohort"] == ["custom-oai-model"]


def test_open_gen_only_rejects_judge_crosscheck(tmp_path, monkeypatch):
    qpath = tmp_path / "open_q.jsonl"
    _write_jsonl(qpath, _open_items())
    models_cfg = {
        "cohort": [{"id": "m1", "tier": "t", "label": "M1", "backend": "openai_compat"}],
        "judges": {"primary_model": "j1", "crosscheck_model": "j2", "personas": ["p1"]},
    }
    monkeypatch.setattr(RB, "load_configs", lambda: (_run_cfg(), models_cfg))
    args = argparse.Namespace(
        questions=str(qpath),
        out=str(tmp_path / "out"),
        models="m1",
        runs=1,
        limit=0,
        max_parallel=1,
        condition="neutral",
        gen_only=True,
        judge_crosscheck=True,
    )
    with pytest.raises(SystemExit, match="--gen-only cannot be combined"):
        RB.run_open(args)


# --------------------------------------------------------------------------- #
# mc live mode: 0 judge calls + openai_compat backend forwarding
# --------------------------------------------------------------------------- #


def test_mc_live_mode_zero_judge_calls_and_openai_compat(tmp_path, monkeypatch):
    qpath = tmp_path / "mc_q.jsonl"
    _write_jsonl(qpath, _mc_items()[:2])
    out_dir = tmp_path / "mc_live"

    models_cfg = {
        "cohort": [
            {
                "id": "compat-model",
                "tier": "compat",
                "label": "Compat Model",
                "backend": "openai_compat",
                "backend_opts": {"openai_base_url": "http://127.0.0.1:8080/v1", "openai_no_auth": True},
            }
        ]
    }
    monkeypatch.setattr(RB, "load_configs", lambda: (_run_cfg(), models_cfg))
    monkeypatch.setattr(
        judgemod, "build_judge_prompt", lambda *a, **kw: pytest.fail("MC must never call judge")
    )

    seen_jobs = []

    class FakeRunner:
        def __init__(self, cfg, cache_dir):
            self.total_spend_usd = 0.0

        def map(self, jobs, on_done=None):
            seen_jobs.extend(jobs)
            answers = ["ANSWER: B", "ANSWER: E"]
            out = []
            for i, (j, ans) in enumerate(zip(jobs, answers)):
                res = R.CallResult(
                    ok=True,
                    text=ans,
                    model_requested=j["model"],
                    model_served=None,
                    provider_model=j["model"],
                    effort=j["effort"],
                    backend="openai_compat",
                )
                out.append(res)
                if on_done:
                    on_done(i, j, res)
            return out

    monkeypatch.setattr(RB, "Runner", FakeRunner)

    args = argparse.Namespace(
        questions=str(qpath),
        out=str(out_dir),
        models="compat-model",
        runs=1,
        limit=0,
        max_parallel=1,
        condition="neutral",
        import_responses=None,
    )
    RB.run_mc(args)

    assert len(seen_jobs) == 2
    assert all(j["backend"] == "openai_compat" for j in seen_jobs)
    assert all(j["backend_opts"]["openai_no_auth"] is True for j in seen_jobs)

    scored = [json.loads(l) for l in (out_dir / "mc_responses.jsonl").read_text().splitlines()]
    assert [r["correct"] for r in scored] == [True, True]
    assert [r["parsed_letter"] for r in scored] == ["B", "E"]


# --------------------------------------------------------------------------- #
# mc --import-responses: model-agnostic deterministic JSONL scoring
# --------------------------------------------------------------------------- #


def test_mc_import_responses_scores_custom_jsonl_deterministically(tmp_path, monkeypatch):
    qpath = tmp_path / "mc_q.jsonl"
    _write_jsonl(qpath, _mc_items())
    import_path = tmp_path / "external_responses.jsonl"

    # Mix of a known cohort model and a completely external/unregistered model,
    # using different valid answer phrasings, a hedge parse-failure, a 5-choice
    # 'E' answer, and a transport failure (call_ok=False).
    imported = [
        {"model": "known-model", "question_id": "q_four", "text": "ANSWER: B"},
        {"model": "known-model", "question_id": "q_five", "answer": "E"},
        {"model": "known-model", "question_id": "q_third", "response": "The correct answer is A."},
        {"model": "external-tier-x", "tier": "gemini", "label": "External X",
         "question_id": "q_four", "text": "C"},  # wrong
        {"model": "external-tier-x", "tier": "gemini", "label": "External X",
         "question_id": "q_five", "text": "ANSWER: A or E"},  # hedged -> parse fail
        {"model": "external-tier-x", "tier": "gemini", "label": "External X",
         "question_id": "q_third", "call_ok": False, "error": "timeout"},
    ]
    _write_jsonl(import_path, imported)

    models_cfg = {
        "cohort": [
            {"id": "known-model", "tier": "known", "label": "Known Model", "backend": "openai_compat"}
        ]
    }
    monkeypatch.setattr(RB, "load_configs", lambda: (_run_cfg(), models_cfg))
    # Neither Runner nor judge may ever be touched during import scoring.
    monkeypatch.setattr(RB, "Runner", lambda *a, **kw: pytest.fail("Runner must not be instantiated"))
    monkeypatch.setattr(judgemod, "build_judge_prompt", lambda *a, **kw: pytest.fail("Judge must not be called"))

    out_dir = tmp_path / "mc_imported"
    args = argparse.Namespace(
        questions=str(qpath),
        out=str(out_dir),
        models="",
        runs=0,
        limit=0,
        max_parallel=0,
        condition="neutral",
        import_responses=str(import_path),
    )
    RB.run_mc(args)

    scored = [json.loads(l) for l in (out_dir / "mc_responses.jsonl").read_text().splitlines()]
    assert len(scored) == 6
    by_key = {(r["model"], r["question_id"]): r for r in scored}

    # Known model enriched from cohort config and all 3 correct
    assert by_key[("known-model", "q_four")]["correct"] is True
    assert by_key[("known-model", "q_four")]["label"] == "Known Model"
    assert by_key[("known-model", "q_five")]["parsed_letter"] == "E"
    assert by_key[("known-model", "q_five")]["correct"] is True
    assert by_key[("known-model", "q_third")]["parsed_letter"] == "A"
    assert by_key[("known-model", "q_third")]["correct"] is True

    # External unregistered model scored cleanly without needing models.yaml entry
    assert by_key[("external-tier-x", "q_four")]["correct"] is False
    assert by_key[("external-tier-x", "q_four")]["parse_ok"] is True
    assert by_key[("external-tier-x", "q_four")]["label"] == "External X"
    assert by_key[("external-tier-x", "q_five")]["parse_ok"] is False
    assert by_key[("external-tier-x", "q_five")]["correct"] is False
    assert by_key[("external-tier-x", "q_third")]["call_ok"] is False
    assert by_key[("external-tier-x", "q_third")]["correct"] is False

    snap = json.loads((out_dir / "config_snapshot.json").read_text())
    assert snap["mc"]["source"] == "import_responses"
    assert set(snap["mc"]["cohort"]) == {"known-model", "external-tier-x"}

    # Output JSONL flows cleanly into DeseretBench's official analyzer.
    eval_cohort = [
        {"id": "known-model", "tier": "known", "label": "Known Model"},
        {"id": "external-tier-x", "tier": "gemini", "label": "External X"},
    ]
    summary = analyze_mc(out_dir / "mc_responses.jsonl", eval_cohort, seed=7, n_boot=100, ci=0.95)
    assert summary["overall"]["known-model"]["mean"] == pytest.approx(1.0)
    assert summary["overall"]["known-model"]["n"] == 3
    # call_ok=False excluded from external-tier-x denominator (2 ok calls, 0 correct)
    assert summary["overall"]["external-tier-x"]["n"] == 2
    assert summary["overall"]["external-tier-x"]["n_call_failed"] == 1
    assert summary["overall"]["external-tier-x"]["mean"] == pytest.approx(0.0)


def test_mc_import_responses_filters_models_and_validates_qids(tmp_path):
    items = _mc_items()
    recs = [
        {"model": "m1", "question_id": "q_four", "text": "B"},
        {"model": "m2", "question_id": "q_four", "text": "A"},
    ]
    scored, cohort = RB.score_imported_mc(items, recs, requested_models="m1")
    assert len(scored) == 1 and scored[0]["model"] == "m1" and scored[0]["correct"] is True
    assert [c["id"] for c in cohort] == ["m1"]

    with pytest.raises(SystemExit, match="unknown question_id"):
        RB.score_imported_mc(items, [{"model": "m1", "question_id": "does_not_exist", "text": "A"}])

    with pytest.raises(SystemExit, match="not found in imported responses"):
        RB.score_imported_mc(items, recs, requested_models="m3")


# --------------------------------------------------------------------------- #
# runner: pluggable backend registration
# --------------------------------------------------------------------------- #


def test_register_backend_pluggable_adapter(tmp_path, monkeypatch):
    monkeypatch.setitem(R._BACKENDS, "custom_dummy", None)
    calls = {"n": 0}

    def fake_adapter(model, system, prompt, effort, timeout, opts):
        calls["n"] += 1
        return R.CallResult(
            ok=True,
            text="ANSWER: A",
            model_requested=model,
            model_served=None,
            provider_model=model,
            effort=effort,
            backend="custom_dummy",
        )

    R.register_backend("custom_dummy", fake_adapter)
    rn = R.Runner({"runner": {"backend": "custom_dummy", "max_retries": 1}}, cache_dir=tmp_path)
    r1 = rn.call("any-model", "sys", "prompt", "low")
    r2 = rn.call("any-model", "sys", "prompt", "low")
    assert r1.ok and r1.text == "ANSWER: A" and r1.backend == "custom_dummy"
    assert r2.cache_hit is True and calls["n"] == 1

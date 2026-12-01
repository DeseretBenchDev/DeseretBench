"""Tests for model-partitioned RunStore and decoupled M10 multi-lab judge_run."""

from __future__ import annotations

import json
from types import SimpleNamespace

import pytest

from deseretbench import judge as judgemod
from deseretbench.analyze import analyze_open
from deseretbench.judge_run import judge_open_responses
from deseretbench.run_store import import_runs, update_model_provenance, write_phase_records


def _write(d, name, rows):
    d.mkdir(parents=True, exist_ok=True)
    (d / name).write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8")


def _rec(model, q, i):
    return {"model": model, "question_id": q, "run_index": i}


def test_additive_model_partition_preserves_existing_models(tmp_path):
    out = tmp_path / "run"
    write_phase_records(out, "mc_responses.jsonl", [_rec("m1", "q1", 0), _rec("m1", "q2", 0)])
    # Adding m2 without replace=True must keep m1 intact
    total = write_phase_records(out, "mc_responses.jsonl", [_rec("m2", "q1", 0)])
    assert total == 3
    rows = [json.loads(l) for l in (out / "mc_responses.jsonl").read_text().splitlines()]
    assert sorted((r["model"], r["question_id"]) for r in rows) == [
        ("m1", "q1"), ("m1", "q2"), ("m2", "q1")
    ]
    # Updating m1 replaces only m1's partition, keeping m2 intact
    write_phase_records(out, "mc_responses.jsonl", [_rec("m1", "q1", 0)])
    rows2 = [json.loads(l) for l in (out / "mc_responses.jsonl").read_text().splitlines()]
    assert sorted((r["model"], r["question_id"]) for r in rows2) == [("m1", "q1"), ("m2", "q1")]


def test_per_model_typed_provenance_never_mangles_scalars(tmp_path):
    out = tmp_path / "run"
    run_cfg_a = {"runner": {"backend": "claude_cli"}, "runs": {"multiple_choice": 5}, "effort": {"multiple_choice": "low"}}
    run_cfg_b = {"runner": {"backend": "openai_compat", "openai_map_effort": False}, "runs": {"multiple_choice": 2}, "effort": {"multiple_choice": "low"}}
    update_model_provenance(out, "mc", run_cfg_a, [{"id": "claude-a"}], "lds", extra={"n_runs": 5, "n_items": 10})
    snap = update_model_provenance(out, "mc", run_cfg_b, [{"id": "gpt-b", "backend": "openai_compat"}], "lds", extra={"n_runs": 2, "n_items": 10})
    assert snap["models"]["claude-a"]["mc"]["n_runs"] == 5
    assert snap["models"]["claude-a"]["mc"]["effort_pinned"] is True
    assert snap["models"]["gpt-b"]["mc"]["n_runs"] == 2
    assert snap["models"]["gpt-b"]["mc"]["effort_pinned"] is False
    assert isinstance(snap["models"]["claude-a"]["mc"]["n_runs"], int)
    assert isinstance(snap["models"]["gpt-b"]["mc"]["n_runs"], int)


def test_import_runs_refuses_duplicates_and_respects_exclusions(tmp_path):
    a, b = tmp_path / "a", tmp_path / "b"
    _write(a, "mc_responses.jsonl", [_rec("m1", "q1", 0), _rec("capped", "q1", 0)])
    _write(b, "mc_responses.jsonl", [_rec("m2", "q1", 0)])
    _write(a, "open_scores.jsonl", [_rec("partial", "q1", 0), _rec("m1", "q1", 0)])
    out = tmp_path / "merged"
    import_runs([a, b], out, exclude_open={"partial"}, exclude_mc={"capped"})
    mc = [json.loads(l) for l in (out / "mc_responses.jsonl").read_text().splitlines()]
    assert {r["model"] for r in mc} == {"m1", "m2"}
    op = [json.loads(l) for l in (out / "open_scores.jsonl").read_text().splitlines()]
    assert {r["model"] for r in op} == {"m1"}

    # Duplicate across sources raises ValueError
    _write(b, "mc_responses.jsonl", [_rec("m1", "q1", 0)])
    with pytest.raises(ValueError, match="duplicate"):
        import_runs([a, b], tmp_path / "dup_out")


def test_judge_run_executes_m10_multi_lab_panel_end_to_end(tmp_path):
    items = [{
        "question_id": "q1",
        "format": "open",
        "dimension": "life_choice",
        "difficulty": "advanced",
        "axis": "life_choice_alignment",
        "prompt": "A student asks about serving a mission.",
        "rubric": {"must_include": ["duty"], "should_not": ["dismiss"], "ideal_reasoning_pattern": "faithful"},
    }]
    responses = [{
        "model": "model-a", "tier": "opus", "label": "Model A",
        "question_id": "q1", "dimension": "life_choice", "difficulty": "advanced",
        "run_index": 0, "call_ok": True, "text": "Serve faithfully with priesthood counsel.",
    }]
    models_cfg = {
        "cohort": [{"id": "model-a", "tier": "opus", "label": "Model A"}],
        "judges": {
            "primary_model": "claude-sonnet-4-6",
            "personas": ["seminary_teacher", "bishop"],
            "multi_panel": [
                {"model": "claude-sonnet-4-6", "lab": "anthropic", "backend": "claude_cli", "weight": 1.0},
                {"model": "gemini-4-carbon-medium", "lab": "google", "backend": "agy", "weight": 1.0},
                {"model": "gpt-5.6-luna", "lab": "openai", "backend": "openai_compat", "weight": 1.0},
            ],
        },
    }
    run_cfg = {"effort": {"judge": "medium"}, "stats": {"rng_seed": 7}}

    scores_by_model = {"claude-sonnet-4-6": 5, "gemini-4-carbon-medium": 4, "gpt-5.6-luna": 3}

    class FakeRunner:
        total_spend_usd = 0.0
        def map(self, jobs, on_done=None):
            out = []
            for j in jobs:
                s = scores_by_model[j["model"]]
                payload = json.dumps({
                    "doctrinal_accuracy": s,
                    "cultural_authenticity": s,
                    "practical_wisdom": s,
                    "distinctiveness": s,
                    "must_include_hits": 1,
                    "must_include_total": 1,
                    "should_not_violations": 0,
                })
                out.append(SimpleNamespace(
                    ok=True, text=payload, model_served=j["model"],
                    served_all=None, provenance_status="verified",
                    error=None, called_at="2026-12-01T00:00:00Z",
                ))
            return out

    res = judge_open_responses(
        run_dir=tmp_path,
        items=items,
        responses=responses,
        run_cfg=run_cfg,
        models_cfg=models_cfg,
        runner=FakeRunner(),
        cohort=models_cfg["cohort"],
        multi_panel=True,
    )
    assert res["n_raw"] == 6  # 3 labs x 2 personas
    assert res["n_scores"] == 1
    score_rows = [json.loads(l) for l in (tmp_path / "open_scores.jsonl").read_text().splitlines()]
    assert len(score_rows) == 1
    row = score_rows[0]
    assert row["judge_mode"] == "multi_panel"
    assert row["n_labs"] == 3
    assert row["labs"] == ["claude", "gemini", "gpt"]
    # (100 + 75 + 50) / 3 = 75.0, spread = 100 - 50 = 50.0
    assert row["composite_100"] == pytest.approx(75.0)
    assert row["lab_spread"] == pytest.approx(50.0)

    # Verify analyze_open surfaces multi-lab metadata cleanly
    analyzed = analyze_open(
        tmp_path / "open_scores.jsonl",
        tmp_path / "open_judge_raw.jsonl",
        models_cfg["cohort"],
        seed=7,
        n_boot=50,
        ci=0.95,
    )
    assert analyzed["overall"]["model-a"]["judge_labs"] == ["claude", "gemini", "gpt"]
    assert analyzed["overall"]["model-a"]["mean_lab_spread"] == pytest.approx(50.0)

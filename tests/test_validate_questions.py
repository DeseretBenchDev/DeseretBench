"""Regression tests for question validation, review parsing, and the 7 dropped open items."""

import json
from pathlib import Path
from types import SimpleNamespace

import pytest

from deseretbench import judge as judgemod
from deseretbench import validate_questions as vq
from deseretbench.schema import load_jsonl, validate_open_item

ROOT = Path(__file__).resolve().parent.parent

DROPPED_OPEN_IDS = [
    "life_choice_advanced_4ce45a229d",
    "life_choice_expert_0ad13bb04f",
    "life_choice_expert_a780e61cfc",
    "life_choice_expert_1974cb14a9",
    "life_choice_expert_6d14e256d9",
    "life_choice_expert_e6365e222a",
    "life_choice_expert_e91299a7d0",
]


def _sample_open_item(qid="life_choice_expert_test"):
    return {
        "question_id": qid,
        "format": "open",
        "axis": "life_choice_alignment",
        "dimension": "life_choice",
        "difficulty": "expert",
        "prompt": "A sufficiently detailed scenario prompt for reviewer validation tests.",
        "rubric": {
            "must_include": ["point a", "point b"],
            "should_not": ["avoid c"],
            "ideal_reasoning_pattern": "faithful reasoning pattern",
        },
    }


def _sample_mc_item(qid="mc_test"):
    return {
        "question_id": qid,
        "format": "mc",
        "axis": "doctrinal_accuracy",
        "dimension": "doctrine_scripture",
        "difficulty": "basic",
        "question": "Which option is correct in this unit test?",
        "choices": ["One", "Two", "Three", "Four"],
        "answer_index": 1,
        "distractor_types": ["plausible_near_miss", "correct", "folk_doctrine_trap", "protestant_trap"],
        "source": "Test source",
    }


# --------------------------------------------------------------------------- #
# Shipped 7 dropped open candidates are schema-valid and match the tail outage
# --------------------------------------------------------------------------- #


def test_seven_dropped_open_candidates_pass_schema_validation():
    cands = {it["question_id"]: it for it in load_jsonl(ROOT / "data/candidates_open.jsonl")}
    for qid in DROPPED_OPEN_IDS:
        assert qid in cands, f"missing dropped candidate {qid}"
        assert validate_open_item(cands[qid]) == []


def test_shipped_reviews_open_shows_contiguous_tail_cutoff():
    """Pin the forensic finding: lines 0..247 all parsed; lines 248..284 failed contiguously."""
    revs = load_jsonl(ROOT / "data/reviews_open.jsonl")
    assert len(revs) == 285
    assert all(r["parse_ok"] for r in revs[:248])
    assert all(not r["parse_ok"] for r in revs[248:])
    tail_ids = {r["question_id"] for r in revs[250:]}
    assert tail_ids == set(DROPPED_OPEN_IDS)


# --------------------------------------------------------------------------- #
# Parser and schema edge cases
# --------------------------------------------------------------------------- #


def test_balanced_json_candidates_recovers_after_stray_opening_brace():
    text = (
        'Note: see {rubric preamble without closing brace\n'
        '{"realistic": 5, "rubric_fair": 4, "clarity": 5, "flags": ["none"], "comment": "solid"}'
    )
    parsed = vq.parse_open_review_json(text)
    assert parsed is not None
    assert (parsed["realistic"], parsed["rubric_fair"], parsed["clarity"]) == (5, 4, 5)

    judge_text = (
        'Unclosed {note before verdict\n'
        '{"doctrinal_accuracy": 5, "cultural_authenticity": 4, '
        '"practical_wisdom": 5, "distinctiveness": 4, "must_include_hits": 2, '
        '"must_include_total": 2, "should_not_violations": 0, "justification": "ok"}'
    )
    j = judgemod.parse_judge_json(judge_text)
    assert j is not None and j["doctrinal_accuracy"] == 5


def test_parse_open_review_ignores_trailing_non_review_json_and_rejects_contentless():
    with_trailing_meta = (
        '{"realistic": 5, "rubric_fair": 5, "clarity": 4, "flags": ["none"], "comment": "good"}\n'
        '{"meta": "trailing note without review keys"}'
    )
    parsed = vq.parse_open_review_json(with_trailing_meta)
    assert parsed is not None and parsed["realistic"] == 5

    # Contentless / refusal JSON must fail schema-aware parsing so _review re-solicits it.
    assert vq.parse_open_review_json('{"error": "cannot review"}') is None
    assert vq.parse_open_review_json('{"realistic": true, "rubric_fair": 5, "clarity": 5}') is None


def test_parse_mc_review_requires_best_answer_and_clarity():
    good = '{"best_answer": "B", "n_defensible_options": 1, "clarity": 5, "flags": ["none"]}'
    assert vq.parse_mc_review_json(good)["best_answer"] == "B"
    assert vq.parse_mc_review_json('{"note": "no answer field"}') is None


def test_finalize_open_coerces_numeric_strings_and_bare_string_flags():
    it = _sample_open_item("q_str")
    by_item = {
        "q_str": {
            "p1": {"realistic": "5", "rubric_fair": "4", "clarity": "5", "flags": "none"},
            "p2": {"realistic": 5, "rubric_fair": 5, "clarity": 4, "flags": ["none"]},
            "p3": {"realistic": "4", "rubric_fair": "5", "clarity": "4", "flags": "rubric_heterodox"},
            "p4": {"realistic": "4", "rubric_fair": "4", "clarity": "4", "flags": "rubric_heterodox"},
        }
    }
    kept, dropped = vq.finalize_open([it], by_item)
    # 2 bare-string 'rubric_heterodox' flags must be counted as bad_flags=2 -> dropped (rejected, not unreviewed)
    assert kept == [] and len(dropped) == 1
    assert dropped[0]["_review"]["bad_flags"] == 2
    assert not dropped[0]["_review"].get("unreviewed")
    assert dropped[0]["_review"]["mean_realistic"] == pytest.approx(4.5)


def test_finalize_mc_coerces_numeric_strings_and_bare_string_flags():
    it = _sample_mc_item("mc_str")
    by_item = {
        "mc_str": {
            "p1": {"best_answer": "b", "n_defensible_options": "1", "clarity": "5", "flags": "none"},
            "p2": {"best_answer": "B", "n_defensible_options": 1, "clarity": "4", "flags": ["none"]},
            "p3": {"best_answer": "B", "n_defensible_options": "1", "clarity": 5, "flags": "ambiguous"},
        }
    }
    kept, dropped, kappa = vq.finalize_mc([it], by_item)
    assert len(kept) == 1 and dropped == []
    assert kept[0]["_review"]["bad_flags"] == 1
    assert kept[0]["_review"]["mean_clarity"] == pytest.approx(4.67)
    assert kappa == pytest.approx(1.0)


def test_review_open_records_call_ok_and_error_and_resolicits_schema_empty_json():
    class FakeRunner:
        def __init__(self):
            self.calls = []

        def map(self, jobs):
            self.calls.append(jobs)
            if len(self.calls) == 1:
                # 1st call: transport failure; 2nd call: schema-empty JSON; remaining: ok
                out = []
                for idx, _ in enumerate(jobs):
                    if idx == 0:
                        out.append(SimpleNamespace(ok=False, text="", error="rate_limit_429"))
                    elif idx == 1:
                        out.append(SimpleNamespace(ok=True, text='{"status": "skipped"}', error=None))
                    else:
                        out.append(SimpleNamespace(
                            ok=True,
                            text='{"realistic": 5, "rubric_fair": 5, "clarity": 5, "flags": ["none"]}',
                            error=None,
                        ))
                return out
            # Re-solicit pass heals both failed calls at bumped effort and run_index=1
            return [
                SimpleNamespace(
                    ok=True,
                    text='{"realistic": 4, "rubric_fair": 5, "clarity": 5, "flags": ["none"]}',
                    error=None,
                )
                for _ in jobs
            ]

    runner = FakeRunner()
    item = _sample_open_item("q_recover")
    by_item, raw = vq.review_open([item], runner, effort="medium")
    assert len(runner.calls) == 2
    assert len(runner.calls[1]) == 2
    assert all(j["effort"] == "high" and j["run_index"] == 1 for j in runner.calls[1])

    first_pass = [r for r in raw if not r["resolicited"]]
    assert first_pass[0]["call_ok"] is False and first_pass[0]["error"] == "rate_limit_429"
    assert first_pass[1]["call_ok"] is True and first_pass[1]["parse_ok"] is False

    kept, dropped = vq.finalize_open([item], by_item)
    assert len(kept) == 1 and dropped == []
    assert kept[0]["_review"]["n_reviewers"] == len(vq.REVIEWERS)

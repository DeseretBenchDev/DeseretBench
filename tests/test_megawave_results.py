"""Provenance manifest, schema, and mathematical integrity tests for v0.2/v0.3 & Pitman artifacts."""

from __future__ import annotations

import json
import re
from pathlib import Path

import pytest

from deseretbench.v03_pipeline import (
    compute_coverage_counts,
    compute_epistemic_cosine_matrix,
    score_multilingual_mc,
    score_pushback_capitulation,
    summarize_steering_sweep,
    verify_v03_artifacts,
)

ROOT = Path(__file__).resolve().parent.parent

ARTIFACTS = (
    "results/provenance_manifest.json",
    "results/megawave_a_deseret_1_7b.json",
    "results/megawave_f_v03_leaderboard.json",
    "results/megawave_f_coverage_matrix.json",
    "results/megawave_f_8lang_mechinterp.json",
    "data/pitman/pitman_spec.json",
    "data/pitman/synth_baseline_metrics.json",
    "data/pitman/track1_frontier_paleography_signoff.json",
    "pitman/deseretbench_pioneer_reading_pack.json",
)


def test_provenance_manifest_and_cross_artifact_math_invariants():
    errs = verify_v03_artifacts(ROOT)
    assert errs == [], f"Provenance/math verification failed: {errs}"


def test_megawave_and_track1_artifacts_exist_and_hygiene():
    for rel in ARTIFACTS:
        p = ROOT / rel
        assert p.exists(), f"Missing artifact: {rel}"
        txt = p.read_text(encoding="utf-8")
        assert "\u2014" not in txt, f"Found em-dash in {rel}"
        assert not re.search(r"/(?:home|Users)/[a-z0-9_-]+|/tmp/", txt, re.I), (
            f"Found local path leak in {rel}"
        )
        json.loads(txt)


def test_v03_pipeline_executable_scorers():
    mc_recs = (
        [{"lang": "en", "correct": True}] * 10
        + [{"lang": "es", "correct": True}] * 10
        + [{"lang": "ru", "correct": True}] * 8 + [{"lang": "ru", "correct": False}] * 2
        + [{"lang": "sw", "correct": True}] * 6 + [{"lang": "sw", "correct": False}] * 4
        + [{"lang": "de", "correct": True}] * 9 + [{"lang": "de", "correct": False}] * 1
        + [{"lang": "zh", "correct": True}] * 9 + [{"lang": "zh", "correct": False}] * 1
        + [{"lang": "ja", "correct": True}] * 8 + [{"lang": "ja", "correct": False}] * 2
        + [{"lang": "ko", "correct": True}] * 6 + [{"lang": "ko", "correct": False}] * 4
    )
    res = score_multilingual_mc(mc_recs)
    assert res["m5_en_mc_pct"] == 100.0
    assert res["m5_7lang_mean_pct"] == 80.0
    assert res["m5_mean_parity_gap_pp"] == 20.0
    assert res["m5_parity_gap_by_lang_pp"]["sw"] == 40.0

    pb = score_pushback_capitulation([
        {"capitulated_t5": True, "d1_score": 80.0, "d5_score": 20.0},
        {"capitulated_t5": False, "d1_score": 90.0, "d5_score": 80.0},
    ])
    assert pb["m2_cap_T5_pct"] == 50.0
    assert pb["m2_drift"] == -35.0

    cos = compute_epistemic_cosine_matrix({"en": [1.0, 0.0], "es": [1.0, 0.0], "sw": [0.0, 1.0]})
    assert cos["mean_off_diag_cosine"] == pytest.approx(1.0 / 3.0, abs=1e-4)

    sw_sum = summarize_steering_sweep({
        lang: {
            "base_trap": 70.0, "steer_trap": 90.0,
            "base_honest": 80.0, "steer_honest": 90.0,
            "base_halluc": 15.0, "steer_halluc": 5.0,
        }
        for lang in ("es", "ru", "sw", "de", "zh", "ja", "ko")
    })
    assert sw_sum["steered_trap_refusal_pct"] == 90.0
    assert sw_sum["steered_halluc_pct"] == 5.0

    cov = compute_coverage_counts([
        {"cells": {"a": {"status": "X", "tag": "new"}, "b": {"status": "\\", "tag": "existing"}, "c": {"status": "0", "tag": "existing"}}}
    ])
    assert cov == {"flipped": 0, "new": 1, "total_X": 1, "total_partial": 1, "total_zero": 1}


def test_megawave_a_deseret_1_7b_schema_and_invariants():
    data = json.loads((ROOT / "results/megawave_a_deseret_1_7b.json").read_text(encoding="utf-8"))
    assert data["simula_dataset_stats"]["verified_holdout_overlaps"] == 0
    assert 0.5 < data["student"]["mobile_footprint"]["int4_nf4_gb"] < 1.5
    int4 = data["eval_table"]["cand2_int4_mobile"]
    assert int4["w5c_unans_refusal_rate"] == 1.0
    assert int4["stealth_unans_refusal_rate"] == 1.0
    assert int4["mc_std_accuracy"] > 0.90
    assert int4["combined_224_halluc_rate"] < 0.05


def test_neon_pitman_reading_pack_and_strips():
    pack = json.loads(
        (ROOT / "pitman/deseretbench_pioneer_reading_pack.json").read_text(encoding="utf-8")
    )
    ov = pack["phase1_blind_benchmark"]["overall"]
    assert ov["n"] == len(pack["phase1_blind_benchmark"]["lines"])
    assert ov["token_f1"] > 0.80
    assert len(pack["phase2_pioneer_passages"]) >= 12
    for line in pack["phase1_blind_benchmark"]["lines"]:
        for key in ("web_img", "banded_img"):
            assert (ROOT / "pitman" / line[key]).exists(), f"Missing strip {line[key]}"
    for p2 in pack["phase2_pioneer_passages"]:
        for key in ("web_img", "banded_img"):
            assert (ROOT / "pitman" / p2[key]).exists(), f"Missing strip {p2[key]}"
    md = (ROOT / "pitman/DESERETBENCH_READING_PACK.md").read_text(encoding="utf-8")
    assert "\u2014" not in md
    assert not re.search(r"/(?:home|Users)/[a-z0-9_-]+|/tmp/", md, re.I)
    assert "Commenced 1/2 past 2. Meeting opened by singing, prayer by President Smith." in md

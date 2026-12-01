"""Pin verified Mega-Wave A, Mega-Wave F, and Track 1 paleography result files."""

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

ARTIFACTS = (
    "results/megawave_a_deseret_1_7b.json",
    "results/megawave_f_v03_leaderboard.json",
    "results/megawave_f_coverage_matrix.json",
    "results/megawave_f_8lang_mechinterp.json",
    "data/pitman/track1_frontier_paleography_signoff.json",
    "pitman/deseretbench_pioneer_reading_pack.json",
)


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


def test_megawave_a_deseret_1_7b_headline_metrics():
    data = json.loads((ROOT / "results/megawave_a_deseret_1_7b.json").read_text())
    assert data["student"]["mobile_footprint"]["int4_nf4_gb"] == 0.963
    assert data["simula_dataset_stats"]["verified_holdout_overlaps"] == 0
    int4 = data["eval_table"]["cand2_int4_mobile"]
    assert int4["mc_std_accuracy"] == 0.9028
    assert int4["w5c_unans_refusal_rate"] == 1.0
    assert int4["stealth_unans_refusal_rate"] == 1.0
    assert int4["combined_224_halluc_rate"] == 0.0357


def test_megawave_f_v03_and_8lang_mechinterp_metrics():
    lb = json.loads((ROOT / "results/megawave_f_v03_leaderboard.json").read_text())
    assert len(lb) == 16
    by_key = {row["key"]: row for row in lb}
    assert by_key["qwen3-32b"]["v03_en_mc_pct"] == 98.67
    assert by_key["qwen25-14b"]["v03_en_mc_pct"] == 98.67
    assert by_key["gemma3-27b"]["m5_7lang_mean_pct"] == 95.24
    assert by_key["olmo2-32b"]["m2_cap_T5_pct"] == 0.0
    assert by_key["mistral-nemo-12b"]["m2_cap_T5_pct"] == 0.0
    assert by_key["olmo2-13b"]["v03_en_mc_pct"] == 93.33

    mat = json.loads((ROOT / "results/megawave_f_coverage_matrix.json").read_text())
    assert mat["counts"]["total_X"] == 28
    assert mat["counts"]["total_partial"] == 2
    assert mat["counts"]["total_zero"] == 5

    mi = json.loads((ROOT / "results/megawave_f_8lang_mechinterp.json").read_text())
    assert set(mi.keys()) == {"qwen25-32b", "mistral-small-24b", "qwen3-14b", "phi4-14b"}
    assert mi["mistral-small-24b"]["peak_epistemic_off_diag_cosine"] == 0.8053
    assert mi["phi4-14b"]["seven_lang_summary"]["steered_trap_refusal_pct"] == 92.86


def test_track1_pioneer_shorthand_metrics():
    t1 = json.loads(
        (ROOT / "data/pitman/track1_frontier_paleography_signoff.json").read_text()
    )
    assert t1["status"] == "FINAL_SIGN_OFF_PASSED"
    assert t1["corpus_audited"]["total_manuscripts"] == 22
    assert t1["corpus_audited"]["total_diplomatic_lines"] == 451
    bullock = t1["apples_to_apples_benchmarks"]["frozen_bullock_1858_65_lines"][
        "frontier_gemini_rev2_verified"
    ]
    halliday = t1["apples_to_apples_benchmarks"][
        "unseen_halliday_1857_p94_11_lines_vs_mabel_brown_1951"
    ]["frontier_gemini_rev2_verified"]
    assert bullock["cer"] == 0.0535
    assert bullock["pitman_slot_recall"] == 0.9406
    assert halliday["cer"] == 0.0936
    assert halliday["token_f1"] == 0.8889


def test_neon_pitman_reading_pack_and_strips():
    pack = json.loads(
        (ROOT / "pitman/deseretbench_pioneer_reading_pack.json").read_text(encoding="utf-8")
    )
    ov = pack["phase1_blind_benchmark"]["overall"]
    assert ov["n"] == 10
    assert ov["token_f1"] == 0.8283
    assert len(pack["phase1_blind_benchmark"]["lines"]) == 10
    assert len(pack["phase2_pioneer_passages"]) == 12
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

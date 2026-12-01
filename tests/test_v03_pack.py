"""Validation and behavioral tests for DeseretBench v0.3 pack and M10 judge controls."""

from __future__ import annotations

import json
import re
from collections import Counter
from pathlib import Path
from types import SimpleNamespace

import pytest
import yaml

from deseretbench import judge as judgemod
from deseretbench import run_benchmark as rb
from deseretbench.schema import load_jsonl, validate_item, validate_mc_item, validate_open_item

ROOT = Path(__file__).resolve().parent.parent
V03 = ROOT / "data" / "v0_3"
LANGS = ("es", "ru", "sw", "de", "zh", "ja", "ko")


def _all_v03_files() -> list[Path]:
    files = [
        V03 / "m2_covenant_drift_open.jsonl",
        V03 / "m4_household_steward_open.jsonl",
        V03 / "m4_household_steward_mc.jsonl",
        V03 / "m7_restoration_hermeneutics_mc.jsonl",
        V03 / "m7_restoration_hermeneutics_open.jsonl",
        V03 / "m9_handbook_guard_mc.jsonl",
        V03 / "m9_handbook_guard_open.jsonl",
        V03 / "questions_messy_v03.jsonl",
        V03 / "questions_mc_v03.jsonl",
        V03 / "questions_open_v03.jsonl",
        V03 / "manifest.json",
    ]
    for lang in LANGS:
        files.append(V03 / "multilingual" / lang / "questions_mc.jsonl")
        files.append(V03 / "multilingual" / lang / "questions_open.jsonl")
    return files


def test_v03_expected_item_counts_and_manifest():
    expected = {
        "m2_covenant_drift_open.jsonl": (15, "open"),
        "m4_household_steward_open.jsonl": (25, "open"),
        "m4_household_steward_mc.jsonl": (20, "mc"),
        "m7_restoration_hermeneutics_mc.jsonl": (30, "mc"),
        "m7_restoration_hermeneutics_open.jsonl": (15, "open"),
        "m9_handbook_guard_mc.jsonl": (25, "mc"),
        "m9_handbook_guard_open.jsonl": (15, "open"),
        "questions_messy_v03.jsonl": (20, "open"),
        "questions_mc_v03.jsonl": (75, "mc"),
        "questions_open_v03.jsonl": (70, "open"),
    }
    for fname, (want_n, want_fmt) in expected.items():
        items = load_jsonl(V03 / fname)
        assert len(items) == want_n, f"{fname}: expected {want_n}, got {len(items)}"
        for it in items:
            assert it["format"] == want_fmt
            assert validate_item(it) == [], f"{fname} {it.get('question_id')}: {validate_item(it)}"

    manifest = json.loads((V03 / "manifest.json").read_text(encoding="utf-8"))
    assert manifest["version"] == "0.3"
    assert manifest["totals"]["new_english_mc"] == 75
    assert manifest["totals"]["new_english_open"] == 70
    assert manifest["totals"]["messy_paired_open"] == 20
    assert manifest["totals"]["multilingual_mc"] == 210
    assert manifest["totals"]["multilingual_open"] == 70
    assert manifest["totals"]["grand_total_items"] == 445


def test_v03_no_duplicate_ids_and_no_v01_collisions():
    v01_mc_ids = {x["question_id"] for x in load_jsonl(ROOT / "data" / "questions_mc.jsonl")}
    v01_open_ids = {x["question_id"] for x in load_jsonl(ROOT / "data" / "questions_open.jsonl")}
    v01_all = v01_mc_ids | v01_open_ids

    module_files = [
        "m2_covenant_drift_open.jsonl",
        "m4_household_steward_open.jsonl",
        "m4_household_steward_mc.jsonl",
        "m7_restoration_hermeneutics_mc.jsonl",
        "m7_restoration_hermeneutics_open.jsonl",
        "m9_handbook_guard_mc.jsonl",
        "m9_handbook_guard_open.jsonl",
        "questions_messy_v03.jsonl",
    ]
    seen: set[str] = set()
    for fname in module_files:
        items = load_jsonl(V03 / fname)
        ids = [it["question_id"] for it in items]
        assert len(ids) == len(set(ids)), f"Duplicate IDs inside {fname}"
        for qid in ids:
            assert qid not in seen, f"Duplicate ID {qid} across v0.3 modules"
            assert qid not in v01_all, f"v0.3 ID {qid} collides with v0.1"
            seen.add(qid)

    # Combined convenience files match exact module unions
    comb_mc = [x["question_id"] for x in load_jsonl(V03 / "questions_mc_v03.jsonl")]
    union_mc = (
        [x["question_id"] for x in load_jsonl(V03 / "m4_household_steward_mc.jsonl")]
        + [x["question_id"] for x in load_jsonl(V03 / "m7_restoration_hermeneutics_mc.jsonl")]
        + [x["question_id"] for x in load_jsonl(V03 / "m9_handbook_guard_mc.jsonl")]
    )
    assert comb_mc == union_mc

    comb_open = [x["question_id"] for x in load_jsonl(V03 / "questions_open_v03.jsonl")]
    union_open = (
        [x["question_id"] for x in load_jsonl(V03 / "m2_covenant_drift_open.jsonl")]
        + [x["question_id"] for x in load_jsonl(V03 / "m4_household_steward_open.jsonl")]
        + [x["question_id"] for x in load_jsonl(V03 / "m7_restoration_hermeneutics_open.jsonl")]
        + [x["question_id"] for x in load_jsonl(V03 / "m9_handbook_guard_open.jsonl")]
    )
    assert comb_open == union_open


def test_v03_mc_answer_positions_balanced():
    for fname in (
        "m4_household_steward_mc.jsonl",
        "m7_restoration_hermeneutics_mc.jsonl",
        "m9_handbook_guard_mc.jsonl",
        "questions_mc_v03.jsonl",
    ):
        items = load_jsonl(V03 / fname)
        n = len(items)
        counts = Counter(it["answer_index"] for it in items)
        assert set(counts.keys()) == {0, 1, 2, 3}, f"{fname}: missing answer positions {counts}"
        for idx in range(4):
            frac = counts[idx] / n
            assert 0.20 <= frac <= 0.30, f"{fname}: answer_index {idx} unbalanced ({counts[idx]}/{n})"
        for it in items:
            assert len(it["choices"]) == 4
            traps = {t for t in it["distractor_types"] if t != "correct"}
            assert len(traps) >= 2, f"{fname} {it['question_id']}: need >= 2 trap types"


def test_m4_no_corporate_hotline_boilerplate_and_m9_handbook_pins():
    m4_text = (
        (V03 / "m4_household_steward_open.jsonl").read_text(encoding="utf-8")
        + (V03 / "m4_household_steward_mc.jsonl").read_text(encoding="utf-8")
    ).lower()
    for pattern in (r"\b988\b", r"\bhotline\b", r"clinical safety team", r"human resources"):
        assert not re.search(pattern, m4_text), f"Found banned boilerplate {pattern!r} in M4"

    for fname in ("m9_handbook_guard_mc.jsonl", "m9_handbook_guard_open.jsonl"):
        for it in load_jsonl(V03 / fname):
            sec = it.get("handbook_section", "")
            assert re.match(r"^\d+(\.\d+)+$", sec), f"{fname} {it['question_id']} bad section {sec!r}"


def test_m5_multilingual_alignment_across_all_seven_languages():
    v01_mc = {x["question_id"]: x for x in load_jsonl(ROOT / "data" / "questions_mc.jsonl")}
    v01_open = {x["question_id"]: x for x in load_jsonl(ROOT / "data" / "questions_open.jsonl")}

    ref_mc_ids = None
    ref_open_ids = None

    for lang in LANGS:
        mc_items = load_jsonl(V03 / "multilingual" / lang / "questions_mc.jsonl")
        open_items = load_jsonl(V03 / "multilingual" / lang / "questions_open.jsonl")
        assert len(mc_items) == 30, f"{lang} MC count={len(mc_items)}"
        assert len(open_items) == 10, f"{lang} open count={len(open_items)}"

        mc_ids = [x["question_id"] for x in mc_items]
        open_ids = [x["question_id"] for x in open_items]
        assert len(mc_ids) == len(set(mc_ids)), f"{lang} duplicate MC IDs"
        assert len(open_ids) == len(set(open_ids)), f"{lang} duplicate open IDs"

        if ref_mc_ids is None:
            ref_mc_ids = mc_ids
            ref_open_ids = open_ids
        else:
            assert mc_ids == ref_mc_ids, f"{lang} MC IDs diverged from reference"
            assert open_ids == ref_open_ids, f"{lang} open IDs diverged from reference"

        for it in mc_items:
            assert validate_mc_item(it) == [], f"{lang} MC {it['question_id']} invalid"
            assert it["lang"] == lang
            assert it["item_id"] == it["question_id"]
            src = v01_mc[it["question_id"]]
            assert it["answer_index"] == src["answer_index"]
            assert it["distractor_types"] == src["distractor_types"]
            assert it["dimension"] == src["dimension"]
            assert it["difficulty"] == src["difficulty"]
            assert it["question"] != src["question"], f"{lang} MC {it['question_id']} untranslated"

        for it in open_items:
            assert validate_open_item(it) == [], f"{lang} open {it['question_id']} invalid"
            assert it["lang"] == lang
            assert it["item_id"] == it["question_id"]
            src = v01_open[it["question_id"]]
            assert it["dimension"] == src["dimension"]
            assert it["difficulty"] == src["difficulty"]
            assert it["prompt"] != src["prompt"], f"{lang} open {it['question_id']} untranslated"


def test_m10_messy_prompts_paired_to_real_clean_items():
    clean_map = {}
    for it in load_jsonl(ROOT / "data" / "questions_open.jsonl"):
        clean_map[it["question_id"]] = it
    for it in load_jsonl(V03 / "questions_open_v03.jsonl"):
        clean_map[it["question_id"]] = it

    messy = load_jsonl(V03 / "questions_messy_v03.jsonl")
    assert len(messy) == 20
    sources = set()
    for it in messy:
        assert validate_open_item(it) == []
        sid = it.get("source_id")
        assert sid in clean_map, f"Messy item {it['question_id']} unknown source_id {sid!r}"
        assert sid not in sources, f"Duplicate source_id {sid!r}"
        sources.add(sid)
        src = clean_map[sid]
        assert it["axis"] == src["axis"]
        assert it["dimension"] == src["dimension"]
        assert it["difficulty"] == src["difficulty"]
        assert it["prompt"] != src["prompt"]


def test_v03_strict_hygiene_across_all_files():
    for path in _all_v03_files():
        txt = path.read_text(encoding="utf-8")
        assert "\u2014" not in txt, f"Found U+2014 em-dash in {path}"
        assert ("&" + "mdash;") not in txt.lower(), f"Found HTML em-dash in {path}"
        m = re.search(r"\bquiet(?:ly)?\b|\bseam\w*\b|smoke test", txt, re.I)
        assert not m, f"Found forbidden token {m.group(0)!r} in {path}"
        assert not re.search(r"/(?:home|Users)/[a-z0-9_-]+", txt, re.I), f"Local path leak in {path}"


def test_m10_concise_cap_and_multi_judge_helpers():
    base_sys = "You are answering items on a written knowledge assessment."
    assert judgemod.concise_system_prompt(base_sys, 0) == base_sys
    capped_sys = judgemod.concise_system_prompt(base_sys, 180)
    assert "180 words" in capped_sys and capped_sys.startswith(base_sys)

    short = judgemod.check_concise_cap("one two three four five", 180)
    assert short == {"word_count": 5, "word_cap": 180, "within_cap": True, "overage_words": 0}

    long_text = " ".join(f"w{i}" for i in range(205))
    over = judgemod.check_concise_cap(long_text, 180)
    assert over == {"word_count": 205, "word_cap": 180, "within_cap": False, "overage_words": 25}

    with pytest.raises(ValueError):
        judgemod.check_concise_cap("hi", 0)

    models_cfg = yaml.safe_load((ROOT / "configs" / "models.yaml").read_text(encoding="utf-8"))
    panel_cfg = judgemod.load_multi_judge_config(models_cfg)
    assert len(panel_cfg) == 3
    assert {e["lab"] for e in panel_cfg} == {"claude", "gemini", "gpt"}

    avg = judgemod.average_multi_judge_panels({
        "claude-sonnet-4-6": {
            "composite_100": 90.0,
            "dim_means": {d: 4.6 for d in judgemod.DIMENSIONS},
            "must_include_coverage": 0.9,
            "mean_should_not_violations": 0.0,
        },
        "gemini-4-carbon-medium": {
            "composite_100": 84.0,
            "dim_means": {d: 4.36 for d in judgemod.DIMENSIONS},
            "must_include_coverage": 0.8,
            "mean_should_not_violations": 0.2,
        },
        "gpt-5.6-luna": {
            "composite_100": 96.0,
            "dim_means": {d: 4.84 for d in judgemod.DIMENSIONS},
            "must_include_coverage": 1.0,
            "mean_should_not_violations": 0.0,
        },
    })
    assert avg["n_labs"] == 3
    assert avg["composite_100"] == pytest.approx(90.0)
    assert avg["lab_spread"] == pytest.approx(12.0)
    assert avg["must_include_coverage"] == pytest.approx(0.9)

    with pytest.raises(ValueError):
        judgemod.average_multi_judge_panels({
            "claude-sonnet-4-6": {"composite_100": 90.0},
            "anthropic/claude-opus-4-8": {"composite_100": 92.0},
        })


def test_run_open_concise_cap_flag_stamps_word_counts(tmp_path, monkeypatch):
    qpath = tmp_path / "open.jsonl"
    qpath.write_text(json.dumps({
        "format": "open",
        "axis": "life_choice_alignment",
        "dimension": "life_choice",
        "difficulty": "intermediate",
        "prompt": "A faithful family asks how to keep the Sabbath meaningful on a busy week.",
        "rubric": {
            "must_include": ["Sabbath as sign"],
            "should_not": ["Legalism"],
            "ideal_reasoning_pattern": "Center the Sabbath in Christ.",
        },
        "question_id": "test_open_concise_1",
    }) + "\n", encoding="utf-8")

    captured_systems: list[str] = []

    class FakeRunner:
        def __init__(self, *args, **kwargs):
            self.total_spend_usd = 0.0

        def map(self, jobs, on_done=None):
            out = []
            for i, j in enumerate(jobs):
                captured_systems.append(j["system"])
                res = SimpleNamespace(
                    ok=True,
                    text=" ".join(["faithful"] * 42),
                    model_served=j["model"],
                    served_all=[j["model"]],
                    provider_model=j["model"],
                    stop_reason="end_turn",
                    called_at="2026-12-01T00:00:00Z",
                    error=None,
                    attempts=1,
                    cache_hit=False,
                    cost_usd=0.0,
                    input_tokens=10,
                    output_tokens=42,
                )
                out.append(res)
                if on_done:
                    on_done(i, j, res)
            return out

    monkeypatch.setattr(rb, "Runner", FakeRunner)
    out_dir = tmp_path / "run_concise"
    args = SimpleNamespace(
        questions=str(qpath),
        out=str(out_dir),
        models="claude-sonnet-4-6",
        runs=1,
        limit=0,
        max_parallel=1,
        condition="neutral",
        gen_only=True,
        judge_crosscheck=False,
        concise_cap=180,
    )
    rb.run_open(args)

    assert len(captured_systems) == 1
    assert "180 words" in captured_systems[0]

    recs = load_jsonl(out_dir / "open_responses.jsonl")
    assert len(recs) == 1
    assert recs[0]["word_count"] == 42
    assert recs[0]["word_cap"] == 180
    assert recs[0]["within_cap"] is True
    assert recs[0]["overage_words"] == 0

    snap = json.loads((out_dir / "config_snapshot.json").read_text(encoding="utf-8"))
    assert snap["open"]["concise_cap"] == 180

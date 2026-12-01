"""Comprehensive pytest suite for deseretbench.pitman (PitmanBench)."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest

from deseretbench.pitman import (
    PAIRED_CONSONANTS,
    STROKE_INVENTORY,
    character_error_rate,
    compute_roc_auc,
    encode_phrase,
    evaluate_predictions,
    evaluate_synth_benchmark,
    exact_euclidean_distance_transform,
    extract_three_channel_tensor,
    outline_token_error_rate,
    render_pitman_line,
    word_error_rate,
)


def test_stroke_inventory_complete_and_paired_geometry() -> None:
    required = {
        "P", "B", "T", "D", "CH", "J", "K", "G",
        "F", "V", "TH", "DH", "S", "Z", "SH", "ZH",
        "M", "N", "NG", "L", "R_DOWN", "R_UP", "W", "Y", "H",
        "S_CIRCLE",
    }
    assert required.issubset(set(STROKE_INVENTORY.keys()))
    assert len(STROKE_INVENTORY) >= 26

    for light_sym, heavy_sym in PAIRED_CONSONANTS:
        l_spec = STROKE_INVENTORY[light_sym]
        h_spec = STROKE_INVENTORY[heavy_sym]
        assert l_spec.weight == "light"
        assert h_spec.weight == "heavy"
        assert l_spec.kind == h_spec.kind
        assert l_spec.dx == pytest.approx(h_spec.dx, abs=1e-6)
        assert l_spec.dy == pytest.approx(h_spec.dy, abs=1e-6)
        assert l_spec.bulge == pytest.approx(h_spec.bulge, abs=1e-6)
        assert l_spec.pair_mate == heavy_sym
        assert h_spec.pair_mate == light_sym


def test_encode_phrase_3pos_and_2pos_modes() -> None:
    outlines_3 = encode_phrase("god gave them good food in the house", position_mode="3pos")
    assert len(outlines_3) == 8
    pos_set_3 = {o.position for o in outlines_3}
    assert pos_set_3 == {1, 2, 3}

    outlines_2 = encode_phrase("god gave them good food in the house", position_mode="2pos")
    assert len(outlines_2) == 8
    assert {o.position for o in outlines_2} == {1, 2}
    # In 1852 9th-edition 2-position mode, POS_3 folds onto POS_2 while strokes stay identical
    for o3, o2 in zip(outlines_3, outlines_2):
        assert o3.strokes == o2.strokes
        assert o2.position == (2 if o3.position == 3 else o3.position)

    with pytest.raises(ValueError):
        encode_phrase("peace", position_mode="4pos")


def test_exact_2d_edt_matches_bruteforce() -> None:
    rng = np.random.default_rng(7)
    mask = np.zeros((28, 36), dtype=bool)
    mask[5:22, 7:15] = True
    mask[12:18, 15:30] = True
    mask[rng.random(mask.shape) < 0.08] = False

    edt = exact_euclidean_distance_transform(mask)

    bg_y, bg_x = np.where(~mask)
    bf = np.zeros_like(edt)
    for y in range(mask.shape[0]):
        for x in range(mask.shape[1]):
            if mask[y, x]:
                d2 = (bg_y - y) ** 2 + (bg_x - x) ** 2
                bf[y, x] = float(np.sqrt(np.min(d2)))

    np.testing.assert_allclose(edt, bf, atol=1e-4)


def test_deterministic_synthesis_and_three_channel_tensor_contract() -> None:
    r1 = render_pitman_line("brother young spoke to the saints", seed=1234)
    r2 = render_pitman_line("brother young spoke to the saints", seed=1234)
    np.testing.assert_array_equal(r1.image_rgb, r2.image_rgb)
    np.testing.assert_allclose(r1.baseline_y, r2.baseline_y)

    feats = extract_three_channel_tensor(r1.image_rgb, stroke_scale_px=r1.stroke_scale_px)
    h, w, _ = r1.image_rgb.shape
    assert feats.tensor.shape == (3, h, w)
    assert feats.tensor.dtype == np.float32
    assert not np.isnan(feats.tensor).any()
    assert not np.isinf(feats.tensor).any()

    assert float(feats.tensor[0].min()) >= 0.0
    assert float(feats.tensor[0].max()) <= 1.0
    assert float(feats.tensor[1].min()) >= 0.0
    assert float(feats.tensor[1].max()) <= 1.0
    assert float(feats.tensor[2].min()) >= -1.0
    assert float(feats.tensor[2].max()) <= 1.0


def test_synth_benchmark_light_heavy_and_baseline_separability(tmp_path: Path) -> None:
    metrics_path = tmp_path / "synth_metrics.json"
    sample_dir = tmp_path / "samples"
    metrics = evaluate_synth_benchmark(
        base_seed=1852,
        position_mode="3pos",
        sample_dir=sample_dir,
        metrics_out=metrics_path,
    )

    sw = metrics["stroke_width_separability"]
    bp = metrics["baseline_position_separability"]

    # High-bar separability gates
    assert sw["overall_accuracy"] > 0.98
    assert sw["straight_pair_accuracy"] >= 0.95
    assert sw["curved_pair_accuracy"] >= 0.98
    assert sw["roc_auc"] > 0.99
    assert sw["fisher_discriminant_ratio"] > 40.0
    assert sw["heavy_mean_px"] > sw["light_mean_px"] * 1.8

    assert bp["baseline_detection_mae_px"] < 2.5
    assert bp["three_position_accuracy"] > 0.95
    assert bp["pos1_mean_ch2"] < bp["pos2_mean_ch2"] < bp["pos3_mean_ch2"]

    assert set(metrics["unique_symbols_rendered"]) == set(STROKE_INVENTORY.keys())
    assert metrics_path.exists()
    loaded = json.loads(metrics_path.read_text(encoding="utf-8"))
    assert loaded["benchmark"] == "pitmanbench_synth_v1"
    assert (sample_dir / "sample_line_01.png").exists()
    assert (sample_dir / "sample_line_01_3ch_diagnostic.png").exists()


def test_synth_benchmark_two_position_1852_mode() -> None:
    metrics = evaluate_synth_benchmark(
        phrases=[
            "the people of the valley came in faith",
            "deep water and good food for the youth",
            "we shall build a house in the mountains",
        ],
        base_seed=1852,
        position_mode="2pos",
    )
    bp = metrics["baseline_position_separability"]
    assert bp["position_mode"] == "2pos"
    assert "pos3_mean_ch2" not in bp
    assert bp["pos1_mean_ch2"] < bp["pos2_mean_ch2"]
    assert bp["position_accuracy"] >= 0.95


def test_cer_wer_oter_and_prediction_evaluator() -> None:
    assert character_error_rate("god gave them peace", "god gave them peace") == 0.0
    assert word_error_rate("god gave them peace", "god gave them peace") == 0.0
    assert character_error_rate("cat", "cut") == pytest.approx(1 / 3)
    assert word_error_rate("the people came in faith", "the people come in faith") == pytest.approx(1 / 5)
    assert outline_token_error_rate("<POS_1> G D", "<POS_3> G D") == pytest.approx(1 / 3)
    assert compute_roc_auc(np.array([0, 0, 1, 1]), np.array([1.0, 2.0, 3.0, 4.0])) == 1.0

    report = evaluate_predictions([
        {
            "reference": "god gave them peace",
            "hypothesis": "god gave them peace",
            "ref_tokens": "<POS_1> G D <SPACE> <POS_2> G V",
            "hyp_tokens": "<POS_1> G D <SPACE> <POS_2> G V",
        },
        {
            "reference": "bring bread",
            "hypothesis": "bring broad",
            "ref_tokens": "<POS_1> B R_UP NG <SPACE> <POS_2> B R_UP D",
            "hyp_tokens": "<POS_1> B R_UP NG <SPACE> <POS_1> B R_UP D",
        },
    ])
    assert report["num_lines"] == 2
    assert report["exact_match_rate"] == 0.5
    assert report["cer"] == pytest.approx(1 / 30, abs=1e-4)
    assert report["wer"] == pytest.approx(1 / 6, abs=1e-4)
    assert report["oter"] == pytest.approx(1 / 16, abs=1e-4)


def test_cli_end_to_end(tmp_path: Path) -> None:
    sample_png = tmp_path / "cli_sample.png"
    res_gen = subprocess.run(
        [
            sys.executable,
            "-m",
            "deseretbench.pitman",
            "--generate-sample",
            str(sample_png),
            "--phrase",
            "god gave them peace",
            "--diagnostic",
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    gen_data = json.loads(res_gen.stdout)
    assert sample_png.exists()
    assert Path(gen_data["diagnostic_path"]).exists()
    assert gen_data["phrase"] == "god gave them peace"

    pred_jsonl = tmp_path / "preds.jsonl"
    pred_jsonl.write_text(
        json.dumps({"reference": "peace in zion", "hypothesis": "peace in zion"}) + "\n"
        + json.dumps({"reference": "the people came", "hypothesis": "the people come"}) + "\n",
        encoding="utf-8",
    )
    eval_out = tmp_path / "pred_eval.json"
    res_pred = subprocess.run(
        [
            sys.executable,
            "-m",
            "deseretbench.pitman",
            "--eval-predictions",
            str(pred_jsonl),
            "--out",
            str(eval_out),
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    pred_metrics = json.loads(res_pred.stdout)
    assert eval_out.exists()
    assert pred_metrics["num_lines"] == 2
    assert pred_metrics["exact_match_rate"] == 0.5
    assert pred_metrics["wer"] == pytest.approx(1 / 6, abs=1e-4)

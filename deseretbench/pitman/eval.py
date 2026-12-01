"""Deterministic benchmark harness and HTR metrics for PitmanBench.

Provides:
- Standard edit-distance metrics: CER, WER, and Stage 1 Outline Token Error Rate (OTER)
- Exact Mann-Whitney U ROC-AUC and Fisher discriminant ratio for light/heavy shading
- PitmanBench-Synth end-to-end feature separability harness (Ch 1 shading + Ch 2 baseline)
- PitmanBench-Real prediction evaluator for arbitrary HTR/VLM JSONL outputs
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List, Mapping, Optional, Sequence, Tuple

import numpy as np
from PIL import Image

from deseretbench.pitman.synth import (
    STROKE_INVENTORY,
    StrokeAnnotation,
    extract_three_channel_tensor,
    render_pitman_line,
    save_diagnostic_strip,
)


SAMPLE_HISTORICAL_PHRASES: List[str] = [
    "the people of the valley came in faith",
    "bring the bread and water to the camp",
    "god gave them peace and strength this day",
    "we shall build a house in the mountains",
    "brother young spoke to the saints at noon",
    "the bishop had a vision of zion in peace",
    "judge the truth with zeal and good counsel",
    "the chief measure of treasure is in the heart",
    "walk the path by the river in the morning",
    "the wagon came through the desert to the field",
    "deep water and good food for the youth",
    "keep the book and say the truth of the church",
]


def levenshtein_distance(ref: Sequence[Any], hyp: Sequence[Any]) -> int:
    """Exact Wagner-Fischer Levenshtein edit distance over any sequence of items."""
    n = len(ref)
    m = len(hyp)
    if n == 0:
        return m
    if m == 0:
        return n

    prev = list(range(m + 1))
    curr = [0] * (m + 1)
    for i in range(1, n + 1):
        curr[0] = i
        r_item = ref[i - 1]
        for j in range(1, m + 1):
            cost = 0 if r_item == hyp[j - 1] else 1
            curr[j] = min(
                prev[j] + 1,
                curr[j - 1] + 1,
                prev[j - 1] + cost,
            )
        prev, curr = curr, prev
    return prev[m]


def character_error_rate(reference: str, hypothesis: str) -> float:
    """Compute Character Error Rate (CER) = edit_distance(ref_chars, hyp_chars) / len(ref_chars)."""
    ref = " ".join(reference.strip().split())
    hyp = " ".join(hypothesis.strip().split())
    if not ref:
        return 0.0 if not hyp else 1.0
    return levenshtein_distance(ref, hyp) / len(ref)


def word_error_rate(reference: str, hypothesis: str) -> float:
    """Compute Word Error Rate (WER) = edit_distance(ref_words, hyp_words) / len(ref_words)."""
    ref_words = reference.strip().split()
    hyp_words = hypothesis.strip().split()
    if not ref_words:
        return 0.0 if not hyp_words else 1.0
    return levenshtein_distance(ref_words, hyp_words) / len(ref_words)


def outline_token_error_rate(reference_tokens: str, hypothesis_tokens: str) -> float:
    """Compute Stage 1 Outline Token Error Rate (OTER) on whitespace-delimited Pitman tokens."""
    ref_toks = reference_tokens.strip().split()
    hyp_toks = hypothesis_tokens.strip().split()
    if not ref_toks:
        return 0.0 if not hyp_toks else 1.0
    return levenshtein_distance(ref_toks, hyp_toks) / len(ref_toks)


def compute_roc_auc(y_true: np.ndarray, scores: np.ndarray) -> float:
    """Compute exact ROC-AUC via pairwise Mann-Whitney U rank-sum."""
    pos = scores[y_true == 1]
    neg = scores[y_true == 0]
    if len(pos) == 0 or len(neg) == 0:
        return 0.0
    diff = pos[:, None] - neg[None, :]
    return float(np.mean((diff > 0).astype(np.float64) + 0.5 * (diff == 0).astype(np.float64)))


def _measure_stroke_width_from_channel(
    width_map_px: np.ndarray,
    ann: StrokeAnnotation,
) -> float:
    """Measure a stroke's extracted thickness from Channel 1 along its middle 60%."""
    h, w = width_map_px.shape
    pts = ann.sample_points
    n = len(pts)
    if n < 4:
        return 0.0

    start_idx = max(1, int(0.20 * n))
    end_idx = min(n - 1, max(start_idx + 1, int(0.80 * n)))
    local_peaks: List[float] = []
    for px, py in pts[start_idx:end_idx]:
        ix = int(round(px))
        iy = int(round(py))
        x0 = max(0, ix - 2)
        x1 = min(w, ix + 3)
        y0 = max(0, iy - 2)
        y1 = min(h, iy + 3)
        patch = width_map_px[y0:y1, x0:x1]
        if patch.size > 0:
            local_peaks.append(float(np.max(patch)))

    if not local_peaks:
        return 0.0
    return float(np.median(local_peaks))


def _measure_outline_baseline_offset(
    signed_dist: np.ndarray,
    ann: StrokeAnnotation,
) -> float:
    """Measure Channel 2 signed baseline offset for the anchor point of an outline's first stroke."""
    h, w = signed_dist.shape
    pts = ann.sample_points
    spec = STROKE_INVENTORY[ann.symbol]

    def sample_at(pt: Tuple[float, float]) -> float:
        ix = int(np.clip(round(pt[0]), 0, w - 1))
        iy = int(np.clip(round(pt[1]), 0, h - 1))
        return float(signed_dist[iy, ix])

    if spec.direction == "down":
        return sample_at(pts[-1])
    if spec.direction == "up":
        return sample_at(pts[0])
    return sample_at(pts[len(pts) // 2])


def evaluate_synth_benchmark(
    phrases: Sequence[str] = SAMPLE_HISTORICAL_PHRASES,
    base_seed: int = 1852,
    position_mode: str = "3pos",
    add_degradation: bool = True,
    sample_dir: Optional[Path] = None,
    metrics_out: Optional[Path] = None,
) -> Dict[str, Any]:
    """Run the deterministic PitmanBench-Synth feature-separability benchmark.

    Generates aged-ink Pitman lines across `phrases`, extracts the 3-channel tensor for each,
    and quantifies:
      (a) Channel 1 light-vs-heavy shading separability (accuracy, ROC-AUC, Fisher ratio)
      (b) Channel 2 baseline detection MAE and 3-position / 2-position classification accuracy
    """
    if sample_dir is not None:
        sample_dir.mkdir(parents=True, exist_ok=True)

    light_widths: List[float] = []
    heavy_widths: List[float] = []
    straight_light: List[float] = []
    straight_heavy: List[float] = []
    curved_light: List[float] = []
    curved_heavy: List[float] = []
    baseline_errors_px: List[float] = []

    pos_keys = (1, 2) if position_mode == "2pos" else (1, 2, 3)
    pos_offsets: Dict[int, List[float]] = {k: [] for k in pos_keys}
    symbol_counts: Dict[str, int] = {}
    sample_records: List[Dict[str, Any]] = []

    for idx, phrase in enumerate(phrases):
        rendered = render_pitman_line(
            phrase,
            seed=base_seed + idx * 17,
            add_degradation=add_degradation,
            position_mode=position_mode,
        )
        feats = extract_three_channel_tensor(
            rendered.image_rgb, stroke_scale_px=rendered.stroke_scale_px
        )

        base_err = float(np.mean(np.abs(feats.estimated_baseline_y - rendered.baseline_y)))
        baseline_errors_px.append(base_err)

        seen_first_per_outline = set()
        for ann in rendered.annotations:
            symbol_counts[ann.symbol] = symbol_counts.get(ann.symbol, 0) + 1
            if ann.kind == "circle":
                continue

            meas_w = _measure_stroke_width_from_channel(feats.stroke_width_px, ann)
            if ann.weight == "heavy":
                heavy_widths.append(meas_w)
                if ann.kind == "straight":
                    straight_heavy.append(meas_w)
                elif ann.kind == "arc":
                    curved_heavy.append(meas_w)
            else:
                light_widths.append(meas_w)
                if ann.kind == "straight":
                    straight_light.append(meas_w)
                elif ann.kind == "arc":
                    curved_light.append(meas_w)

            word_key = (idx, ann.outline_index)
            if word_key not in seen_first_per_outline:
                seen_first_per_outline.add(word_key)
                off = _measure_outline_baseline_offset(feats.signed_baseline_dist, ann)
                pos_offsets[ann.position].append(off)

        if idx < 4:
            rec: Dict[str, Any] = {
                "index": idx + 1,
                "phrase": phrase,
                "token_sequence": rendered.token_sequence,
                "image_shape": list(rendered.image_rgb.shape),
                "tensor_shape": list(feats.tensor.shape),
                "baseline_mae_px": round(base_err, 3),
            }
            if sample_dir is not None:
                raw_name = f"sample_line_{idx + 1:02d}.png"
                diag_name = f"sample_line_{idx + 1:02d}_3ch_diagnostic.png"
                Image.fromarray(rendered.image_rgb, mode="RGB").save(sample_dir / raw_name)
                save_diagnostic_strip(rendered, feats, sample_dir / diag_name)
                rec["image_file"] = raw_name
                rec["diagnostic_file"] = diag_name
            sample_records.append(rec)

    lw = np.array(light_widths, dtype=np.float64)
    hw = np.array(heavy_widths, dtype=np.float64)
    y_true = np.concatenate([np.zeros(len(lw), dtype=np.int32), np.ones(len(hw), dtype=np.int32)])
    scores = np.concatenate([lw, hw])

    threshold = 0.5 * (float(np.mean(lw)) + float(np.mean(hw)))
    y_pred = (scores >= threshold).astype(np.int32)
    accuracy = float(np.mean(y_pred == y_true))
    tp = int(np.sum((y_pred == 1) & (y_true == 1)))
    fp = int(np.sum((y_pred == 1) & (y_true == 0)))
    fn = int(np.sum((y_pred == 0) & (y_true == 1)))
    precision = tp / max(1, tp + fp)
    recall = tp / max(1, tp + fn)
    roc_auc = compute_roc_auc(y_true, scores)
    fisher_ratio = float(
        ((np.mean(hw) - np.mean(lw)) ** 2) / (np.var(hw) + np.var(lw) + 1e-9)
    )

    def _subset_acc(l_arr: List[float], h_arr: List[float], thr: float) -> float:
        if not l_arr or not h_arr:
            return 0.0
        la = np.array(l_arr)
        ha = np.array(h_arr)
        return float((np.sum(la < thr) + np.sum(ha >= thr)) / (len(la) + len(ha)))

    straight_acc = _subset_acc(straight_light, straight_heavy, threshold)
    curved_acc = _subset_acc(curved_light, curved_heavy, threshold)

    pos_means = {p: float(np.mean(vals)) for p, vals in pos_offsets.items() if vals}
    pos_correct = 0
    pos_total = 0
    for p, vals in pos_offsets.items():
        for v in vals:
            pred_p = min(pos_means.keys(), key=lambda cand: abs(v - pos_means[cand]))
            if pred_p == p:
                pos_correct += 1
            pos_total += 1
    pos_accuracy = pos_correct / max(1, pos_total)

    baseline_section: Dict[str, Any] = {
        "position_mode": position_mode,
        "baseline_detection_mae_px": round(float(np.mean(baseline_errors_px)), 3),
        "pos1_mean_ch2": round(pos_means.get(1, 0.0), 4),
        "pos2_mean_ch2": round(pos_means.get(2, 0.0), 4),
        "position_accuracy": round(pos_accuracy, 4),
        "three_position_accuracy": round(pos_accuracy, 4),
        "outlines_evaluated": pos_total,
    }
    if 3 in pos_means:
        baseline_section["pos3_mean_ch2"] = round(pos_means[3], 4)

    metrics: Dict[str, Any] = {
        "benchmark": "pitmanbench_synth_v1",
        "base_seed": base_seed,
        "position_mode": position_mode,
        "degradation_enabled": add_degradation,
        "num_phrases": len(phrases),
        "total_full_strokes_evaluated": int(len(lw) + len(hw)),
        "light_stroke_count": int(len(lw)),
        "heavy_stroke_count": int(len(hw)),
        "unique_symbols_rendered": sorted(symbol_counts.keys()),
        "stroke_width_separability": {
            "light_mean_px": round(float(np.mean(lw)), 3),
            "light_std_px": round(float(np.std(lw)), 3),
            "heavy_mean_px": round(float(np.mean(hw)), 3),
            "heavy_std_px": round(float(np.std(hw)), 3),
            "decision_threshold_px": round(threshold, 3),
            "overall_accuracy": round(accuracy, 4),
            "straight_pair_accuracy": round(straight_acc, 4),
            "curved_pair_accuracy": round(curved_acc, 4),
            "precision_heavy": round(precision, 4),
            "recall_heavy": round(recall, 4),
            "roc_auc": round(roc_auc, 4),
            "fisher_discriminant_ratio": round(fisher_ratio, 3),
        },
        "baseline_position_separability": baseline_section,
        "samples": sample_records,
    }

    if metrics_out is not None:
        metrics_out.parent.mkdir(parents=True, exist_ok=True)
        metrics_out.write_text(json.dumps(metrics, indent=2) + "\n", encoding="utf-8")

    return metrics


def evaluate_predictions(records: Sequence[Mapping[str, str]]) -> Dict[str, Any]:
    """Evaluate corpus-level CER, WER, and optional OTER for PitmanBench-Real or Stage 1/2 runs.

    Each record requires `reference` and `hypothesis` strings, and may optionally include
    `ref_tokens` and `hyp_tokens` for Stage 1 Pitman outline token error rate (OTER).
    """
    if not records:
        return {
            "benchmark": "pitmanbench_eval_v1",
            "num_lines": 0,
            "cer": 0.0,
            "wer": 0.0,
            "exact_match_rate": 0.0,
            "oter": None,
        }

    total_char_edits = 0
    total_ref_chars = 0
    total_word_edits = 0
    total_ref_words = 0
    exact_matches = 0

    total_tok_edits = 0
    total_ref_toks = 0
    has_tokens = False

    per_line_cer: List[float] = []
    per_line_wer: List[float] = []

    for rec in records:
        ref = " ".join(str(rec.get("reference", "")).strip().split())
        hyp = " ".join(str(rec.get("hypothesis", "")).strip().split())
        if ref == hyp:
            exact_matches += 1

        c_edits = levenshtein_distance(ref, hyp)
        total_char_edits += c_edits
        total_ref_chars += max(1, len(ref)) if ref else 0
        per_line_cer.append(character_error_rate(ref, hyp))

        ref_w = ref.split()
        hyp_w = hyp.split()
        w_edits = levenshtein_distance(ref_w, hyp_w)
        total_word_edits += w_edits
        total_ref_words += len(ref_w)
        per_line_wer.append(word_error_rate(ref, hyp))

        if "ref_tokens" in rec and "hyp_tokens" in rec:
            has_tokens = True
            rt = str(rec["ref_tokens"]).strip().split()
            ht = str(rec["hyp_tokens"]).strip().split()
            total_tok_edits += levenshtein_distance(rt, ht)
            total_ref_toks += len(rt)

    corpus_cer = total_char_edits / max(1, total_ref_chars)
    corpus_wer = total_word_edits / max(1, total_ref_words)
    corpus_oter = (total_tok_edits / max(1, total_ref_toks)) if has_tokens else None

    return {
        "benchmark": "pitmanbench_eval_v1",
        "num_lines": len(records),
        "cer": round(corpus_cer, 4),
        "wer": round(corpus_wer, 4),
        "mean_line_cer": round(float(np.mean(per_line_cer)), 4),
        "mean_line_wer": round(float(np.mean(per_line_wer)), 4),
        "exact_match_rate": round(exact_matches / len(records), 4),
        "oter": round(corpus_oter, 4) if corpus_oter is not None else None,
    }

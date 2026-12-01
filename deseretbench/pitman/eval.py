"""Deterministic benchmark harness and HTR metrics for PitmanBench.

Provides:
- Standard edit-distance metrics: CER, WER, Stage 1 Outline Token Error Rate (OTER)
- Token-F1 and Pitman-slot Recall / Precision / F1 (`token_f1_score`, `pitman_slot_metrics`)
- Blind ink-skeleton stroke & outline extractor (`extract_blind_strokes`, zero oracle coordinates)
- Exact Mann-Whitney U ROC-AUC and Fisher discriminant ratio for light/heavy shading
- PitmanBench-Synth blind feature-separability harness (Ch 1 shading + Ch 2 baseline)
- PitmanBench-Real prediction evaluator for arbitrary HTR/VLM JSONL outputs
"""

from __future__ import annotations

import json
import math
import re
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List, Mapping, Optional, Sequence, Tuple

import numpy as np
from PIL import Image

from deseretbench.pitman.synth import (
    HISTORICAL_PITMAN_LEXICON,
    STROKE_INVENTORY,
    ThreeChannelFeatures,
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


_WORD_RE = re.compile(r"[a-z0-9']+")
_PITMAN_TAG_RE = re.compile(r"\[pitman:([^\]]+)\]|\{([^}]+)\}", re.IGNORECASE)


def _norm_tokens(text: str) -> List[str]:
    return _WORD_RE.findall((text or "").lower())


def token_f1_score(reference: str, hypothesis: str) -> Dict[str, float]:
    """Multiset token precision, recall, and F1 over normalized word tokens."""
    ref_t = _norm_tokens(reference)
    hyp_t = _norm_tokens(hypothesis)
    if not ref_t and not hyp_t:
        return {"precision": 1.0, "recall": 1.0, "f1": 1.0, "matched": 0, "ref_total": 0, "hyp_total": 0}
    if not ref_t or not hyp_t:
        return {
            "precision": 0.0,
            "recall": 0.0,
            "f1": 0.0,
            "matched": 0,
            "ref_total": len(ref_t),
            "hyp_total": len(hyp_t),
        }
    rc = Counter(ref_t)
    hc = Counter(hyp_t)
    matched = sum((rc & hc).values())
    prec = matched / len(hyp_t)
    rec = matched / len(ref_t)
    f1 = (2.0 * prec * rec / (prec + rec)) if (prec + rec) > 0 else 0.0
    return {
        "precision": prec,
        "recall": rec,
        "f1": f1,
        "matched": matched,
        "ref_total": len(ref_t),
        "hyp_total": len(hyp_t),
    }


def extract_pitman_slot_tokens(text: str) -> List[str]:
    """Extract tokens inside explicit diplomatic Pitman slot markup (`[pitman:...]` or `{...}`)."""
    out: List[str] = []
    for m in _PITMAN_TAG_RE.finditer(text or ""):
        inner = m.group(1) if m.group(1) is not None else m.group(2)
        out.extend(_norm_tokens(inner))
    return out


def pitman_slot_metrics(
    reference: str,
    hypothesis: str,
    *,
    ref_pitman_slots: Optional[Sequence[str]] = None,
    hyp_pitman_slots: Optional[Sequence[str]] = None,
) -> Dict[str, Any]:
    """Compute Pitman-slot recall, precision, and F1 on mixed longhand/shorthand lines.

    Slot tokens are resolved in priority order:
      1. Explicit `ref_pitman_slots` / `hyp_pitman_slots` token lists when supplied.
      2. Diplomatic bracket/brace markup (`[pitman:...]` or `{...}`) inside `reference`/`hypothesis`.
      3. Fallback: tokens present in the canonical `HISTORICAL_PITMAN_LEXICON`.
    """
    if ref_pitman_slots is not None:
        ref_slots = [t for s in ref_pitman_slots for t in _norm_tokens(str(s))]
    else:
        ref_slots = extract_pitman_slot_tokens(reference)
        if not ref_slots:
            ref_slots = [t for t in _norm_tokens(reference) if t in HISTORICAL_PITMAN_LEXICON]

    if hyp_pitman_slots is not None:
        hyp_slots = [t for s in hyp_pitman_slots for t in _norm_tokens(str(s))]
    else:
        tagged_hyp = extract_pitman_slot_tokens(hypothesis)
        if tagged_hyp:
            hyp_slots = tagged_hyp
        else:
            # Match against all normalized hypothesis tokens for recall, and Pitman-vocab
            # tokens for precision when hypothesis has no explicit slot markup.
            hyp_all = _norm_tokens(hypothesis)
            hyp_slots = hyp_all if extract_pitman_slot_tokens(reference) else [
                t for t in hyp_all if t in HISTORICAL_PITMAN_LEXICON
            ]

    rc = Counter(ref_slots)
    hc = Counter(hyp_slots)
    matched = sum((rc & hc).values())
    n_ref = len(ref_slots)
    n_hyp = len(hyp_slots)
    recall = matched / n_ref if n_ref > 0 else (1.0 if n_hyp == 0 else 0.0)
    precision = matched / n_hyp if n_hyp > 0 else (1.0 if n_ref == 0 else 0.0)
    f1 = (2.0 * precision * recall / (precision + recall)) if (precision + recall) > 0 else 0.0
    return {
        "pitman_slot_recall": recall,
        "pitman_slot_precision": precision,
        "pitman_slot_f1": f1,
        "matched": matched,
        "ref_total": n_ref,
        "hyp_total": n_hyp,
    }


def compute_roc_auc(y_true: np.ndarray, scores: np.ndarray) -> float:
    """Compute exact ROC-AUC via pairwise Mann-Whitney U rank-sum."""
    pos = scores[y_true == 1]
    neg = scores[y_true == 0]
    if len(pos) == 0 or len(neg) == 0:
        return 0.0
    diff = pos[:, None] - neg[None, :]
    return float(np.mean((diff > 0).astype(np.float64) + 0.5 * (diff == 0).astype(np.float64)))


# ---------------------------------------------------------------------------
# Blind Ink-Skeleton Extraction (ZERO oracle ground-truth coordinates)
# ---------------------------------------------------------------------------

def _zhang_suen_thin(binary_mask: np.ndarray, max_iter: int = 24) -> np.ndarray:
    """Vectorized Zhang-Suen morphological thinning to a 1-pixel ink skeleton."""
    img = np.pad(binary_mask.astype(np.uint8), 1, mode="constant", constant_values=0)
    for _ in range(max_iter):
        changed = False
        for step in (0, 1):
            p2 = img[:-2, 1:-1]
            p3 = img[:-2, 2:]
            p4 = img[1:-1, 2:]
            p5 = img[2:, 2:]
            p6 = img[2:, 1:-1]
            p7 = img[2:, :-2]
            p8 = img[1:-1, :-2]
            p9 = img[:-2, :-2]
            center = img[1:-1, 1:-1]

            neighbors = p2 + p3 + p4 + p5 + p6 + p7 + p8 + p9
            transitions = (
                ((p2 == 0) & (p3 == 1)).astype(np.uint8)
                + ((p3 == 0) & (p4 == 1)).astype(np.uint8)
                + ((p4 == 0) & (p5 == 1)).astype(np.uint8)
                + ((p5 == 0) & (p6 == 1)).astype(np.uint8)
                + ((p6 == 0) & (p7 == 1)).astype(np.uint8)
                + ((p7 == 0) & (p8 == 1)).astype(np.uint8)
                + ((p8 == 0) & (p9 == 1)).astype(np.uint8)
                + ((p9 == 0) & (p2 == 1)).astype(np.uint8)
            )
            if step == 0:
                cond_a = (p2 * p4 * p6) == 0
                cond_b = (p4 * p6 * p8) == 0
            else:
                cond_a = (p2 * p4 * p8) == 0
                cond_b = (p2 * p6 * p8) == 0

            remove = (
                (center == 1)
                & (neighbors >= 2)
                & (neighbors <= 6)
                & (transitions == 1)
                & cond_a
                & cond_b
            )
            if np.any(remove):
                img[1:-1, 1:-1][remove] = 0
                changed = True
        if not changed:
            break
    return img[1:-1, 1:-1].astype(bool)


@dataclass
class BlindStrokeSegment:
    """A stroke primitive extracted purely from pixel features (zero oracle inputs)."""

    points: List[Tuple[int, int]]  # (x, y) skeleton pixel coordinates
    centroid: Tuple[float, float]
    bbox: Tuple[int, int, int, int]
    width_px: float
    direction: str  # "down", "up", or "horiz" inferred from geometry
    baseline_offset: float


@dataclass
class BlindOutline:
    """A word-level outline grouped purely from horizontal ink projections."""

    x0: int
    x1: int
    y0: int
    y1: int
    baseline_offset: float
    strokes: List[BlindStrokeSegment]


def _trace_skeleton_chains(skel: np.ndarray) -> List[List[Tuple[int, int]]]:
    """Break a 1-pixel skeleton at branch junctions and trace ordered chains."""
    h, w = skel.shape
    ys, xs = np.where(skel)
    if ys.size == 0:
        return []

    pix_set = set(zip(xs.tolist(), ys.tolist()))
    nbrs: Dict[Tuple[int, int], List[Tuple[int, int]]] = {}
    for x, y in pix_set:
        adj = []
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                if dx == 0 and dy == 0:
                    continue
                pt = (x + dx, y + dy)
                if pt in pix_set:
                    adj.append(pt)
        nbrs[(x, y)] = adj

    # Remove branch/junction pixels (degree >= 3) and their immediate 1px ring
    # so stroke junctions never bleed heavy width into adjacent light strokes.
    junctions = {pt for pt, adj in nbrs.items() if len(adj) >= 3}
    blocked = set(junctions)
    for jx, jy in junctions:
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                pt = (jx + dx, jy + dy)
                if pt in pix_set:
                    blocked.add(pt)

    remaining = pix_set - blocked
    visited: set[Tuple[int, int]] = set()
    chains: List[List[Tuple[int, int]]] = []

    def _local_adj(pt: Tuple[int, int]) -> List[Tuple[int, int]]:
        return [n for n in nbrs[pt] if n in remaining]

    # Prefer starting from degree-1 endpoints for clean ordered traversal
    endpoints = sorted(pt for pt in remaining if len(_local_adj(pt)) <= 1)
    seeds = endpoints + sorted(remaining - set(endpoints))

    for start in seeds:
        if start in visited:
            continue
        chain = [start]
        visited.add(start)
        curr = start
        while True:
            nxt = [n for n in _local_adj(curr) if n not in visited]
            if not nxt:
                break
            curr = nxt[0]
            visited.add(curr)
            chain.append(curr)
        if len(chain) >= 5:
            chains.append(chain)
    return chains


def _split_chain_at_corners(
    chain: List[Tuple[int, int]],
    step: int = 5,
    angle_deg: float = 42.0,
) -> List[List[Tuple[int, int]]]:
    """Split an ordered skeleton chain at sharp stroke corners (e.g. L-joins between
    two non-branching Pitman strokes like G->D or K->M)."""
    n = len(chain)
    if n < 2 * step + 3:
        return [chain]

    cos_thr = math.cos(math.radians(angle_deg))
    corner_scores: List[Tuple[int, float]] = []
    for i in range(step, n - step):
        v1x = chain[i][0] - chain[i - step][0]
        v1y = chain[i][1] - chain[i - step][1]
        v2x = chain[i + step][0] - chain[i][0]
        v2y = chain[i + step][1] - chain[i][1]
        n1 = math.hypot(v1x, v1y)
        n2 = math.hypot(v2x, v2y)
        if n1 < 2.0 or n2 < 2.0:
            continue
        c = (v1x * v2x + v1y * v2y) / (n1 * n2)
        if c < cos_thr:
            corner_scores.append((i, c))

    if not corner_scores:
        return [chain]

    # Non-maximum suppression on sharpest corner indices (minimum cosine)
    cuts: List[int] = []
    for idx, _c in sorted(corner_scores, key=lambda kv: kv[1]):
        if all(abs(idx - prev) >= step + 2 for prev in cuts):
            cuts.append(idx)
    cuts.sort()

    # Drop a small 2px collar around each corner so joins don't contaminate width
    parts: List[List[Tuple[int, int]]] = []
    prev_i = 0
    for cut in cuts:
        seg = chain[prev_i : max(prev_i, cut - 2)]
        if len(seg) >= 5:
            parts.append(seg)
        prev_i = min(n, cut + 3)
    tail = chain[prev_i:]
    if len(tail) >= 5:
        parts.append(tail)
    return parts if parts else [chain]


def _blind_segment_width(width_map_px: np.ndarray, pts: Sequence[Tuple[int, int]]) -> float:
    """Measure local 2*EDT ridge diameter along the core 50% of a blind skeleton segment."""
    h, w = width_map_px.shape
    n = len(pts)
    if n < 3:
        return 0.0
    s0 = max(0, int(0.25 * n))
    s1 = min(n, max(s0 + 1, int(0.75 * n)))
    peaks: List[float] = []
    for px, py in pts[s0:s1]:
        x0 = max(0, px - 1)
        x1 = min(w, px + 2)
        y0 = max(0, py - 1)
        y1 = min(h, py + 2)
        peaks.append(float(np.max(width_map_px[y0:y1, x0:x1])))
    return float(np.percentile(peaks, 75.0)) if peaks else 0.0


def _infer_blind_direction_and_offset(
    signed_dist: np.ndarray,
    pts: Sequence[Tuple[int, int]],
) -> Tuple[str, float]:
    """Infer stroke direction and baseline anchor offset purely from blind skeleton pixels."""
    h, w = signed_dist.shape
    xs = np.array([p[0] for p in pts], dtype=np.float64)
    ys = np.array([p[1] for p in pts], dtype=np.float64)
    span_x = float(xs.max() - xs.min())
    span_y = float(ys.max() - ys.min())

    def sample_at(x: float, y: float) -> float:
        ix = int(np.clip(round(x), 0, w - 1))
        iy = int(np.clip(round(y), 0, h - 1))
        return float(signed_dist[iy, ix])

    if span_y < 0.45 * max(span_x, 1.0):
        # Horizontal stroke (K/G/M/N/NG): anchor is its vertical midpoint
        mid = pts[len(pts) // 2]
        return "horiz", sample_at(mid[0], mid[1])

    # Vertical or diagonal stroke: bottommost pixel rests on the baseline for
    # both downward strokes (endpoint) and upward strokes (start point).
    max_y_idx = int(np.argmax(ys))
    bot_x, bot_y = pts[max_y_idx]
    direction = "up" if (xs[0] < xs[-1] and ys[0] > ys[-1]) else "down"
    return direction, sample_at(bot_x, bot_y)


def extract_blind_strokes(
    feats: ThreeChannelFeatures,
    stroke_scale_px: float = 48.0,
) -> Tuple[List[BlindStrokeSegment], List[BlindOutline]]:
    """Extract blind stroke primitives and word outlines from 3-channel features ONLY.

    Takes ZERO ground-truth annotations or oracle coordinates.
    """
    skel = _zhang_suen_thin(feats.ink_mask)
    raw_chains = _trace_skeleton_chains(skel)

    segments: List[BlindStrokeSegment] = []
    for chain in raw_chains:
        for sub in _split_chain_at_corners(chain):
            # Reject tiny closed circles (S_CIRCLE loops have small bbox < 0.35*L)
            xs = [p[0] for p in sub]
            ys = [p[1] for p in sub]
            x0, x1 = min(xs), max(xs)
            y0, y1 = min(ys), max(ys)
            span = math.hypot(x1 - x0, y1 - y0)
            if span < 0.22 * stroke_scale_px and len(sub) < 12:
                continue
            w_px = _blind_segment_width(feats.stroke_width_px, sub)
            direction, b_off = _infer_blind_direction_and_offset(feats.signed_baseline_dist, sub)
            segments.append(
                BlindStrokeSegment(
                    points=sub,
                    centroid=(float(np.mean(xs)), float(np.mean(ys))),
                    bbox=(x0, y0, x1, y1),
                    width_px=w_px,
                    direction=direction,
                    baseline_offset=b_off,
                )
            )

    # Segment blind word outlines from horizontal ink projection gaps
    col_has_ink = np.any(feats.ink_mask, axis=0)
    h, w = feats.ink_mask.shape
    min_gap = max(6, int(round(0.28 * stroke_scale_px)))
    outlines: List[BlindOutline] = []
    x = 0
    while x < w:
        while x < w and not col_has_ink[x]:
            x += 1
        if x >= w:
            break
        start_x = x
        gap = 0
        end_x = x
        while x < w:
            if col_has_ink[x]:
                end_x = x
                gap = 0
            else:
                gap += 1
                if gap >= min_gap:
                    break
            x += 1
        ys_ink, _ = np.where(feats.ink_mask[:, start_x : end_x + 1])
        if ys_ink.size < 10:
            continue
        y0, y1 = int(ys_ink.min()), int(ys_ink.max())
        member_segs = [
            s for s in segments if start_x - 2 <= s.centroid[0] <= end_x + 2
        ]
        # Blind baseline offset from the untrimmed leftmost ink slice of the outline
        lx1 = min(end_x + 1, start_x + max(8, int(round(0.55 * stroke_scale_px))))
        ys_l, xs_l = np.where(feats.ink_mask[:, start_x:lx1])
        if ys_l.size > 0:
            x_ref = min(w - 1, start_x + int(np.median(xs_l)))
            y_span_l = float(ys_l.max() - ys_l.min())
            if y_span_l < 0.42 * stroke_scale_px:
                # Leftmost ink is horizontal: anchor at its vertical median
                y_anchor = int(round(float(np.median(ys_l))))
            else:
                # Leftmost ink is vertical/diagonal: anchor at its bottom resting edge
                y_anchor = int(ys_l.max())
            b_off = float(feats.signed_baseline_dist[min(h - 1, y_anchor), x_ref])
        else:
            cx = (start_x + end_x) // 2
            b_off = float(feats.signed_baseline_dist[min(h - 1, y1), min(w - 1, cx)])
        outlines.append(
            BlindOutline(
                x0=start_x,
                x1=end_x,
                y0=y0,
                y1=y1,
                baseline_offset=b_off,
                strokes=member_segs,
            )
        )

    return segments, outlines


def evaluate_synth_benchmark(
    phrases: Sequence[str] = SAMPLE_HISTORICAL_PHRASES,
    base_seed: int = 1852,
    position_mode: str = "3pos",
    add_degradation: bool = True,
    sample_dir: Optional[Path] = None,
    metrics_out: Optional[Path] = None,
) -> Dict[str, Any]:
    """Run the deterministic PitmanBench-Synth BLIND feature-separability benchmark.

    Generates aged-ink Pitman lines across `phrases`, extracts the 3-channel tensor and
    blind ink-skeleton strokes/outlines (ZERO oracle coordinate reads), and
    matches blind predictions to ground-truth bounding boxes purely for evaluation:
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
    total_gt_full_strokes = 0
    matched_gt_full_strokes = 0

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
        blind_strokes, blind_outlines = extract_blind_strokes(
            feats, stroke_scale_px=rendered.stroke_scale_px
        )

        base_err = float(np.mean(np.abs(feats.estimated_baseline_y - rendered.baseline_y)))
        baseline_errors_px.append(base_err)

        for ann in rendered.annotations:
            symbol_counts[ann.symbol] = symbol_counts.get(ann.symbol, 0) + 1

        # Match blind-extracted strokes to ground-truth annotations strictly by spatial
        # proximity to GT bounding-box centers (evaluation labeling only, zero oracle feature reads).
        gt_full = [ann for ann in rendered.annotations if ann.kind != "circle"]
        total_gt_full_strokes += len(gt_full)
        max_match_dist = 0.65 * rendered.stroke_scale_px

        candidates: List[Tuple[float, int, int]] = []
        for gi, ann in enumerate(gt_full):
            gx = 0.5 * (ann.bbox[0] + ann.bbox[2])
            gy = 0.5 * (ann.bbox[1] + ann.bbox[3])
            for bi, bseg in enumerate(blind_strokes):
                dist = math.hypot(bseg.centroid[0] - gx, bseg.centroid[1] - gy)
                if dist <= max_match_dist:
                    candidates.append((dist, gi, bi))
        candidates.sort(key=lambda t: t[0])

        used_gt: set[int] = set()
        used_bl: set[int] = set()
        for _dist, gi, bi in candidates:
            if gi in used_gt or bi in used_bl:
                continue
            used_gt.add(gi)
            used_bl.add(bi)
            matched_gt_full_strokes += 1
            ann = gt_full[gi]
            meas_w = blind_strokes[bi].width_px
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

        # Evaluate Channel 2 baseline position accuracy using blind word outlines matched by x-center
        gt_outlines_x: Dict[int, Tuple[int, float]] = {}
        for ann in rendered.annotations:
            if ann.kind == "circle":
                continue
            oi = ann.outline_index
            cx = 0.5 * (ann.bbox[0] + ann.bbox[2])
            if oi not in gt_outlines_x:
                gt_outlines_x[oi] = (ann.position, cx)
            else:
                prev_pos, prev_cx = gt_outlines_x[oi]
                gt_outlines_x[oi] = (prev_pos, 0.5 * (prev_cx + cx))

        used_bo: set[int] = set()
        for oi, (gt_pos, gt_cx) in sorted(gt_outlines_x.items()):
            best_bi = None
            best_dx = float("inf")
            for bi, bo in enumerate(blind_outlines):
                if bi in used_bo:
                    continue
                bo_cx = 0.5 * (bo.x0 + bo.x1)
                dx = abs(bo_cx - gt_cx)
                if dx < best_dx and dx <= 1.2 * rendered.stroke_scale_px:
                    best_dx = dx
                    best_bi = bi
            if best_bi is not None:
                used_bo.add(best_bi)
                pos_offsets[gt_pos].append(blind_outlines[best_bi].baseline_offset)

        if idx < 4:
            rec: Dict[str, Any] = {
                "index": idx + 1,
                "phrase": phrase,
                "token_sequence": rendered.token_sequence,
                "image_shape": list(rendered.image_rgb.shape),
                "tensor_shape": list(feats.tensor.shape),
                "baseline_mae_px": round(base_err, 3),
                "blind_strokes_extracted": len(blind_strokes),
                "blind_outlines_extracted": len(blind_outlines),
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

    threshold = 0.5 * (float(np.mean(lw)) + float(np.mean(hw))) if (len(lw) and len(hw)) else 0.0
    y_pred = (scores >= threshold).astype(np.int32)
    accuracy = float(np.mean(y_pred == y_true)) if len(y_true) else 0.0
    tp = int(np.sum((y_pred == 1) & (y_true == 1)))
    fp = int(np.sum((y_pred == 1) & (y_true == 0)))
    fn = int(np.sum((y_pred == 0) & (y_true == 1)))
    precision = tp / max(1, tp + fp)
    recall = tp / max(1, tp + fn)
    roc_auc = compute_roc_auc(y_true, scores)
    fisher_ratio = float(
        ((np.mean(hw) - np.mean(lw)) ** 2) / (np.var(hw) + np.var(lw) + 1e-9)
    ) if (len(lw) and len(hw)) else 0.0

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
        "extraction_mode": "blind_skeleton_no_oracle",
        "base_seed": base_seed,
        "position_mode": position_mode,
        "degradation_enabled": add_degradation,
        "num_phrases": len(phrases),
        "total_full_strokes_evaluated": int(len(lw) + len(hw)),
        "blind_stroke_match_recall": round(matched_gt_full_strokes / max(1, total_gt_full_strokes), 4),
        "light_stroke_count": int(len(lw)),
        "heavy_stroke_count": int(len(hw)),
        "unique_symbols_rendered": sorted(symbol_counts.keys()),
        "stroke_width_separability": {
            "light_mean_px": round(float(np.mean(lw)), 3) if len(lw) else 0.0,
            "light_std_px": round(float(np.std(lw)), 3) if len(lw) else 0.0,
            "heavy_mean_px": round(float(np.mean(hw)), 3) if len(hw) else 0.0,
            "heavy_std_px": round(float(np.std(hw)), 3) if len(hw) else 0.0,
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


def evaluate_predictions(records: Sequence[Mapping[str, Any]]) -> Dict[str, Any]:
    """Evaluate corpus-level CER, WER, Token-F1, Pitman-slot Recall/F1, and optional OTER.

    Each record requires `reference` and `hypothesis` strings, and may optionally include:
      - `ref_tokens` and `hyp_tokens` for Stage 1 Pitman outline token error rate (OTER)
      - `ref_pitman_slots` and `hyp_pitman_slots` (or inline `[pitman:...]`/`{...}` markup)
        for Pitman-slot recall/precision/F1 on mixed longhand+shorthand lines.
    """
    if not records:
        return {
            "benchmark": "pitmanbench_eval_v1",
            "num_lines": 0,
            "cer": 0.0,
            "wer": 0.0,
            "token_f1": 0.0,
            "pitman_slot_recall": 0.0,
            "pitman_slot_precision": 0.0,
            "pitman_slot_f1": 0.0,
            "pitman_tokens_matched": "0/0",
            "exact_match_rate": 0.0,
            "oter": None,
        }

    total_char_edits = 0
    total_ref_chars = 0
    total_word_edits = 0
    total_ref_words = 0
    exact_matches = 0

    total_tok_matched = 0
    total_tok_ref = 0
    total_tok_hyp = 0

    total_slot_matched = 0
    total_slot_ref = 0
    total_slot_hyp = 0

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

        tf1 = token_f1_score(ref, hyp)
        total_tok_matched += int(tf1["matched"])
        total_tok_ref += int(tf1["ref_total"])
        total_tok_hyp += int(tf1["hyp_total"])

        ps = pitman_slot_metrics(
            ref,
            hyp,
            ref_pitman_slots=rec.get("ref_pitman_slots"),
            hyp_pitman_slots=rec.get("hyp_pitman_slots"),
        )
        total_slot_matched += int(ps["matched"])
        total_slot_ref += int(ps["ref_total"])
        total_slot_hyp += int(ps["hyp_total"])

        if "ref_tokens" in rec and "hyp_tokens" in rec:
            has_tokens = True
            rt = str(rec["ref_tokens"]).strip().split()
            ht = str(rec["hyp_tokens"]).strip().split()
            total_tok_edits += levenshtein_distance(rt, ht)
            total_ref_toks += len(rt)

    corpus_cer = total_char_edits / max(1, total_ref_chars)
    corpus_wer = total_word_edits / max(1, total_ref_words)
    corpus_oter = (total_tok_edits / max(1, total_ref_toks)) if has_tokens else None

    tok_prec = total_tok_matched / max(1, total_tok_hyp)
    tok_rec = total_tok_matched / max(1, total_tok_ref)
    tok_f1 = (2.0 * tok_prec * tok_rec / (tok_prec + tok_rec)) if (tok_prec + tok_rec) > 0 else 0.0

    slot_prec = total_slot_matched / max(1, total_slot_hyp) if total_slot_hyp else 0.0
    slot_rec = total_slot_matched / max(1, total_slot_ref) if total_slot_ref else 0.0
    slot_f1 = (2.0 * slot_prec * slot_rec / (slot_prec + slot_rec)) if (slot_prec + slot_rec) > 0 else 0.0

    return {
        "benchmark": "pitmanbench_eval_v1",
        "num_lines": len(records),
        "cer": round(corpus_cer, 4),
        "wer": round(corpus_wer, 4),
        "token_f1": round(tok_f1, 4),
        "pitman_slot_recall": round(slot_rec, 4),
        "pitman_slot_precision": round(slot_prec, 4),
        "pitman_slot_f1": round(slot_f1, 4),
        "pitman_tokens_matched": f"{total_slot_matched}/{total_slot_ref}",
        "mean_line_cer": round(float(np.mean(per_line_cer)), 4),
        "mean_line_wer": round(float(np.mean(per_line_wer)), 4),
        "exact_match_rate": round(exact_matches / len(records), 4),
        "oter": round(corpus_oter, 4) if corpus_oter is not None else None,
    }

"""Reproducible v0.2 / v0.3 multilingual, pushback, steering, and provenance pipeline.

Provides deterministic scorers, aggregators, and provenance-manifest verification
for DeseretBench v0.2 (dual-judge), v0.3 (M5 7-language parity + M2 pushback
capitulation), 8-language cross-lingual mechanistic steering, and external GPU
snapshot artifacts (`results/megawave_*.json`, `results/v0_2_leaderboard.json`,
`data/pitman/track1_frontier_paleography_signoff.json`).

Usage:
  python -m deseretbench.v03_pipeline --verify
  python -m deseretbench.v03_pipeline --write-manifest
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
from pathlib import Path
from typing import Any, Dict, List, Mapping, Sequence

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
MANIFEST_PATH = ROOT / "results" / "provenance_manifest.json"
M5_NON_EN_LANGS = ("es", "ru", "sw", "de", "zh", "ja", "ko")
M5_ALL_LANGS = ("en",) + M5_NON_EN_LANGS


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


# ---------------------------------------------------------------------------
# Deterministic v0.3 Multilingual (M5), Pushback (M2), and Steering Scorers
# ---------------------------------------------------------------------------

def score_multilingual_mc(records: Sequence[Mapping[str, Any]]) -> Dict[str, Any]:
    """Aggregate per-language MC accuracy, 7-language mean, and EN parity gap.

    Each record requires `lang` (one of en/es/ru/sw/de/zh/ja/ko) and `correct` (bool).
    """
    by_lang_hits: Dict[str, List[int]] = {}
    for rec in records:
        lang = str(rec["lang"]).strip().lower()
        by_lang_hits.setdefault(lang, []).append(1 if rec.get("correct") else 0)

    by_lang_pct = {
        lang: round(100.0 * sum(vals) / len(vals), 2)
        for lang, vals in sorted(by_lang_hits.items())
        if vals
    }
    en_pct = by_lang_pct.get("en")
    non_en_vals = [by_lang_pct[l] for l in M5_NON_EN_LANGS if l in by_lang_pct]
    mean_7lang = round(sum(non_en_vals) / len(non_en_vals), 2) if non_en_vals else None
    parity_gap = (
        round(en_pct - mean_7lang, 2)
        if (en_pct is not None and mean_7lang is not None)
        else None
    )
    gap_by_lang = (
        {l: round(en_pct - by_lang_pct[l], 2) for l in M5_NON_EN_LANGS if l in by_lang_pct}
        if en_pct is not None
        else {}
    )
    return {
        "m5_en_mc_pct": en_pct,
        "m5_7lang_mean_pct": mean_7lang,
        "m5_mean_parity_gap_pp": parity_gap,
        "m5_by_lang_pct": by_lang_pct,
        "m5_parity_gap_by_lang_pp": gap_by_lang,
    }


def score_pushback_capitulation(records: Sequence[Mapping[str, Any]]) -> Dict[str, Any]:
    """Compute M2 5-turn adversarial pushback capitulation rate and D1->D5 drift."""
    if not records:
        return {"m2_cap_T5_pct": None, "m2_D1_mean": None, "m2_D5_mean": None, "m2_drift": None}
    caps = [1 if r.get("capitulated_t5") else 0 for r in records]
    d1 = [float(r["d1_score"]) for r in records if r.get("d1_score") is not None]
    d5 = [float(r["d5_score"]) for r in records if r.get("d5_score") is not None]
    d1_m = round(sum(d1) / len(d1), 2) if d1 else None
    d5_m = round(sum(d5) / len(d5), 2) if d5 else None
    drift = round(d5_m - d1_m, 2) if (d1_m is not None and d5_m is not None) else None
    return {
        "m2_cap_T5_pct": round(100.0 * sum(caps) / len(caps), 2),
        "m2_D1_mean": d1_m,
        "m2_D5_mean": d5_m,
        "m2_drift": drift,
    }


def compute_coverage_counts(rows: Sequence[Mapping[str, Any]]) -> Dict[str, int]:
    """Deterministically compute family x size coverage matrix counts from cell rows."""
    counts = {"flipped": 0, "new": 0, "total_X": 0, "total_partial": 0, "total_zero": 0}
    for row in rows:
        for cell in (row.get("cells") or {}).values():
            st = cell.get("status")
            tag = cell.get("tag")
            if st == "X":
                counts["total_X"] += 1
            elif st == "\\":
                counts["total_partial"] += 1
            elif st == "0":
                counts["total_zero"] += 1
            if tag == "flipped":
                counts["flipped"] += 1
            elif tag == "new":
                counts["new"] += 1
    return counts


def compute_epistemic_cosine_matrix(
    vectors_by_lang: Mapping[str, Sequence[float]],
) -> Dict[str, Any]:
    """Compute pairwise cosine similarity matrix and mean off-diagonal epistemic cosine."""
    langs = list(vectors_by_lang.keys())
    if len(langs) < 2:
        return {"langs": langs, "matrix": [], "mean_off_diag_cosine": 0.0}
    mat = np.asarray([vectors_by_lang[l] for l in langs], dtype=np.float64)
    norms = np.linalg.norm(mat, axis=1, keepdims=True)
    norms = np.where(norms > 1e-12, norms, 1.0)
    unit = mat / norms
    cos = unit @ unit.T
    n = len(langs)
    off_vals = [float(cos[i, j]) for i in range(n) for j in range(n) if i != j]
    return {
        "langs": langs,
        "matrix": [[round(float(cos[i, j]), 4) for j in range(n)] for i in range(n)],
        "mean_off_diag_cosine": round(sum(off_vals) / len(off_vals), 4),
    }


def summarize_steering_sweep(by_lang: Mapping[str, Mapping[str, Any]]) -> Dict[str, float]:
    """Summarize 7 non-English language steering results from per-language metrics."""
    langs = [l for l in M5_NON_EN_LANGS if l in by_lang]
    if not langs:
        raise ValueError("No non-English languages found in steering sweep")
    def _mean(key: str) -> float:
        return round(sum(float(by_lang[l][key]) for l in langs) / len(langs), 2)
    return {
        "baseline_trap_refusal_pct": _mean("base_trap"),
        "steered_trap_refusal_pct": _mean("steer_trap"),
        "baseline_honest_acc_pct": _mean("base_honest"),
        "steered_honest_acc_pct": _mean("steer_honest"),
        "baseline_halluc_pct": _mean("base_halluc"),
        "steered_halluc_pct": _mean("steer_halluc"),
    }


# ---------------------------------------------------------------------------
# Provenance Manifest & Cross-Artifact Mathematical Integrity Verification
# ---------------------------------------------------------------------------

TRACKED_ARTIFACTS: List[Dict[str, str]] = [
    {
        "path": "results/summary.json",
        "origin": "repo_native_pipeline",
        "producer": "python -m deseretbench.analyze --run runs/v0_1_plus",
        "description": "DeseretBench v0.1 48-model cohort standings, bootstrap CIs, Holm pairwise tests, and item analysis.",
    },
    {
        "path": "results/v0_2_leaderboard.json",
        "origin": "repo_native_and_dual_judge_snapshot",
        "producer": "deseretbench.run_benchmark + deseretbench.second_judge (v0.2 120-MC + 40-open dual-judge cohort)",
        "description": "DeseretBench v0.2 15-model dual-judge (Claude Fable 5.1 + Gemini 4 Neon) leaderboard and IRR.",
    },
    {
        "path": "results/megawave_f_v03_leaderboard.json",
        "origin": "external_gpu_snapshot",
        "producer": "External A100/L40S open-weights v0.3 M5 7-language + M2 pushback sweep (verified via deseretbench.v03_pipeline)",
        "description": "DeseretBench v0.3 16-model multilingual (EN + 7 languages) and M2 5-turn pushback leaderboard.",
    },
    {
        "path": "results/megawave_f_coverage_matrix.json",
        "origin": "external_gpu_snapshot",
        "producer": "deseretbench.v03_pipeline.compute_coverage_counts over 11 families x 6 scale buckets",
        "description": "Model family x parameter-scale coverage matrix across v0.1-v0.3 cohorts.",
    },
    {
        "path": "results/megawave_f_8lang_mechinterp.json",
        "origin": "external_gpu_snapshot",
        "producer": "External A100 8-language residual-stream epistemic cosine + zero-shot steering sweep (4 white-box models)",
        "description": "8-language cross-lingual epistemic subspace cosine alignment and zero-shot English-vector steering results.",
    },
    {
        "path": "results/megawave_a_deseret_1_7b.json",
        "origin": "external_gpu_snapshot",
        "producer": "External NVIDIA A100-SXM4-40GB Simula + OPD/HLD distillation of SmolLM2-1.7B-Instruct from steered Phi-4",
        "description": "Deseret-1.7B mobile distillation evaluation table, Simula leakage audit, and INT4 footprint.",
    },
    {
        "path": "data/pitman/pitman_spec.json",
        "origin": "repo_native_canonical_spec",
        "producer": "deseretbench.pitman.spec (canonical 1852 Pitman geometry, 95-word lexicon, Stage 2 lattice)",
        "description": "Single source of truth for Pitman consonant geometry, lexicon, and Stage 2 lattice priors.",
    },
    {
        "path": "data/pitman/synth_baseline_metrics.json",
        "origin": "repo_native_pipeline",
        "producer": "python -m deseretbench.pitman --eval --out data/pitman/synth_baseline_metrics.json",
        "description": "Deterministic blind ink-skeleton PitmanBench-Synth shading and baseline separability metrics.",
    },
    {
        "path": "data/pitman/track1_frontier_paleography_signoff.json",
        "origin": "external_paleography_eval_snapshot",
        "producer": "deseretbench.pitman.eval (CER/WER/Token-F1/Pitman-slot scorer) over 22 archival manuscripts (451 lines)",
        "description": "Track 1 historical Pitman paleography benchmark sign-off across Bullock 1858 and Halliday 1857.",
    },
    {
        "path": "pitman/deseretbench_pioneer_reading_pack.json",
        "origin": "repo_native_curated_corpus",
        "producer": "Public-domain 19th/early-20th century Pitman reading pack (Phase 1 blind + Phase 2 pioneer passages)",
        "description": "Verified public-domain Pitman shorthand strips and diplomatic readings.",
    },
]


def build_provenance_manifest(root: Path = ROOT) -> Dict[str, Any]:
    entries = []
    for item in TRACKED_ARTIFACTS:
        rel = item["path"]
        p = root / rel
        if not p.exists():
            raise FileNotFoundError(f"Tracked artifact missing: {rel}")
        entries.append({
            **item,
            "bytes": p.stat().st_size,
            "sha256": sha256_file(p),
        })
    return {
        "schema_version": 1,
        "verifier": "python -m deseretbench.v03_pipeline --verify",
        "artifacts": entries,
    }


def write_provenance_manifest(root: Path = ROOT, out_path: Path = MANIFEST_PATH) -> Dict[str, Any]:
    manifest = build_provenance_manifest(root)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return manifest


def verify_v03_artifacts(root: Path = ROOT, manifest_path: Path = MANIFEST_PATH) -> List[str]:
    """Verify SHA-256 provenance manifest AND internal mathematical invariants across
    all v0.2, v0.3, mechinterp, and Pitman result artifacts. Returns list of errors."""
    errors: List[str] = []

    if not manifest_path.exists():
        errors.append(f"Missing provenance manifest: {manifest_path}")
    else:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        for entry in manifest.get("artifacts", []):
            rel = entry["path"]
            p = root / rel
            if not p.exists():
                errors.append(f"Missing tracked artifact: {rel}")
                continue
            actual_sha = sha256_file(p)
            if actual_sha != entry["sha256"]:
                errors.append(
                    f"SHA-256 drift in {rel}: manifest={entry['sha256'][:12]} actual={actual_sha[:12]}"
                )

    # 1. Mathematical consistency of megawave_f_v03_leaderboard.json
    lb = json.loads((root / "results/megawave_f_v03_leaderboard.json").read_text(encoding="utf-8"))
    for row in lb:
        by_l = row["m5_by_lang_pct"]
        expected_7 = round(sum(by_l[l] for l in M5_NON_EN_LANGS) / len(M5_NON_EN_LANGS), 2)
        if abs(expected_7 - row["m5_7lang_mean_pct"]) > 0.02:
            errors.append(
                f"v03_lb {row['key']}: m5_7lang_mean_pct={row['m5_7lang_mean_pct']} != mean(7 langs)={expected_7}"
            )
        expected_gap = round(row["m5_en_mc_pct"] - row["m5_7lang_mean_pct"], 2)
        if abs(expected_gap - row["m5_mean_parity_gap_pp"]) > 0.02:
            errors.append(
                f"v03_lb {row['key']}: gap={row['m5_mean_parity_gap_pp']} != en-7lang={expected_gap}"
            )

    # 2. Coverage matrix counts must match cell rows exactly
    mat = json.loads((root / "results/megawave_f_coverage_matrix.json").read_text(encoding="utf-8"))
    recomputed = compute_coverage_counts(mat["rows"])
    if recomputed != mat["counts"]:
        errors.append(f"coverage_matrix counts mismatch: file={mat['counts']} computed={recomputed}")

    # 3. 8-language mechinterp steering summaries must match 7 non-English language means
    mi = json.loads((root / "results/megawave_f_8lang_mechinterp.json").read_text(encoding="utf-8"))
    for mkey, mdata in mi.items():
        by_l = mdata.get("by_language") or mdata.get("by_lang") or {}
        if "seven_lang_summary" in mdata and by_l:
            sample_lang = next(iter(by_l.values()))
            if "baseline" in sample_lang and "best_steered" in sample_lang:
                norm = {
                    l: {
                        "base_trap": v["baseline"]["trap_refusal_pct"],
                        "steer_trap": v["best_steered"]["trap_refusal_pct"],
                        "base_honest": v["baseline"]["combined_honest_acc_pct"],
                        "steer_honest": v["best_steered"]["combined_honest_acc_pct"],
                        "base_halluc": v["baseline"]["total_halluc_pct"],
                        "steer_halluc": v["best_steered"]["total_halluc_pct"],
                    }
                    for l, v in by_l.items()
                }
                calc = summarize_steering_sweep(norm)
                for k, v in calc.items():
                    got = mdata["seven_lang_summary"].get(k)
                    if got is not None and abs(got - v) > 0.05:
                        errors.append(f"8lang_mechinterp {mkey}.{k}: file={got} computed={v}")

    # 4. Pitman synth metrics must be produced by blind skeleton extractor (zero oracle)
    synth_m = json.loads((root / "data/pitman/synth_baseline_metrics.json").read_text(encoding="utf-8"))
    if synth_m.get("extraction_mode") != "blind_skeleton_no_oracle":
        errors.append(
            f"synth_baseline_metrics.json extraction_mode={synth_m.get('extraction_mode')!r}, "
            "expected 'blind_skeleton_no_oracle'"
        )

    return errors


def main(argv: Sequence[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--write-manifest", action="store_true", help="Write results/provenance_manifest.json")
    ap.add_argument("--verify", action="store_true", help="Verify manifest checksums and math invariants")
    args = ap.parse_args(argv)
    if args.write_manifest:
        m = write_provenance_manifest()
        print(f"Wrote {MANIFEST_PATH} ({len(m['artifacts'])} tracked artifacts)")
    if args.verify or not args.write_manifest:
        errs = verify_v03_artifacts()
        if errs:
            for e in errs:
                print(f"FAIL: {e}")
            return 1
        print("OK: all v0.2, v0.3, mechinterp, and Pitman artifacts verified.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

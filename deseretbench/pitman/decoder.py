"""Stage 2 constrained Pitman outline-to-word Bayesian lattice decoder.

Resolves ambiguous unvocalized Pitman consonant outlines into ranked English word
candidates using:
  1. Canonical outline definitions from `data/pitman/pitman_spec.json`
  2. Acoustic/stroke shading & baseline-position noise confusion weighting
  3. Domain language-model priors (`sermon`, `trial`, `diary`)
  4. Shannon entropy and confidence bands (`Clear`, `Likely`, `Uncertain`)
"""

from __future__ import annotations

import math
from typing import Any, Dict, List, Optional, Sequence, Tuple

from deseretbench.pitman.spec import load_pitman_spec


def _entropy_bits(probs: Sequence[float]) -> float:
    h = 0.0
    for p in probs:
        if p > 1e-12:
            h -= p * math.log2(p)
    return h


def confidence_band(top_prob: float, entropy_bits: float) -> str:
    """Plain-English confidence band matching the Pitman reading convention."""
    if top_prob >= 0.72 and entropy_bits <= 1.05:
        return "Clear"
    if top_prob >= 0.45 and entropy_bits <= 1.65:
        return "Likely"
    return "Uncertain"


def decode_outline_lattice(
    outline_key: str,
    *,
    domain: str = "sermon",
    noise: float = 0.0,
    spec: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Decode one of the canonical Stage 2 ambiguous outline lattices.

    Args:
        outline_key: Key in `pitman_spec.json["stage2_lattice"]` (e.g. "GD", "PT", "KM").
        domain: Historical domain prior ("sermon", "trial", "diary").
        noise: Shading/baseline confusion level in [0.0, 1.0]. At noise=0, alternate-weight
            mate outlines receive negligible weight; as noise rises, alternate-mate candidates
            compete proportionally with primary-outline candidates.
    """
    data = spec or load_pitman_spec()
    lattices = data["stage2_lattice"]
    if outline_key not in lattices:
        raise KeyError(f"Unknown Stage 2 lattice key {outline_key!r}; valid: {sorted(lattices)}")
    if domain not in ("sermon", "trial", "diary"):
        raise ValueError(f"Unknown domain {domain!r}; expected sermon, trial, or diary")
    eps = max(0.0, min(1.0, float(noise)))
    entry = lattices[outline_key]

    # Visual likelihood: primary outline gets (1 - 0.5*eps), alternate mate gets (0.04 + 0.46*eps)
    w_primary = max(0.05, 1.0 - 0.50 * eps)
    w_alt = 0.04 + 0.46 * eps

    scored: List[Dict[str, Any]] = []
    for cand in entry["candidates"]:
        prior = float(cand["priors"][domain])
        vis = w_alt if cand.get("fromAlt") else w_primary
        scored.append({
            "word": cand["word"],
            "from_alt": bool(cand.get("fromAlt")),
            "prior": prior,
            "visual_weight": round(vis, 4),
            "unnorm": prior * vis,
        })

    z = sum(c["unnorm"] for c in scored) or 1.0
    for c in scored:
        c["posterior"] = round(c["unnorm"] / z, 4)
        del c["unnorm"]
    scored.sort(key=lambda c: (-c["posterior"], c["word"]))

    ent = _entropy_bits([c["posterior"] for c in scored])
    top = scored[0]
    return {
        "outline_key": outline_key,
        "pos": entry["pos"],
        "strokes": list(entry["strokes"]),
        "alt_strokes": list(entry["altStrokes"]),
        "domain": domain,
        "noise": round(eps, 3),
        "top_word": top["word"],
        "top_posterior": top["posterior"],
        "entropy_bits": round(ent, 4),
        "confidence": confidence_band(top["posterior"], ent),
        "candidates": scored,
    }


def _invert_lexicon(spec: Dict[str, Any]) -> Dict[Tuple[int, Tuple[str, ...]], List[str]]:
    inv: Dict[Tuple[int, Tuple[str, ...]], List[str]] = {}
    for word, pair in spec["lexicon"].items():
        key = (int(pair[0]), tuple(str(s) for s in pair[1]))
        inv.setdefault(key, []).append(str(word))
    for words in inv.values():
        words.sort()
    return inv


def decode_token_sequence(
    token_sequence: str,
    *,
    position_mode: str = "3pos",
    spec: Optional[Dict[str, Any]] = None,
) -> List[Dict[str, Any]]:
    """Decode a Stage 1 Pitman token sequence (`<POS_1> G D <SPACE> <POS_2> G V`)
    into per-outline candidate lists backed by `pitman_spec.json`."""
    data = spec or load_pitman_spec()
    inv = _invert_lexicon(data)
    if position_mode == "2pos":
        inv_2pos: Dict[Tuple[int, Tuple[str, ...]], List[str]] = {}
        for (pos, strokes), words in inv.items():
            folded = 2 if pos == 3 else pos
            inv_2pos.setdefault((folded, strokes), []).extend(words)
        for words in inv_2pos.values():
            words.sort()
        inv = inv_2pos

    # Also build stroke-only fallback index (ignoring position) for noisy baseline recovery
    by_strokes: Dict[Tuple[str, ...], List[str]] = {}
    for (_pos, strokes), words in inv.items():
        by_strokes.setdefault(strokes, []).extend(words)
    for words in by_strokes.values():
        words.sort()

    chunks = [c.strip() for c in token_sequence.split("<SPACE>") if c.strip()]
    decoded: List[Dict[str, Any]] = []
    for chunk in chunks:
        toks = chunk.split()
        pos = 2
        strokes: List[str] = []
        for t in toks:
            if t.startswith("<POS_") and t.endswith(">"):
                try:
                    pos = int(t[5:-1])
                except ValueError:
                    pos = 2
            else:
                strokes.append(t)
        key = (pos, tuple(strokes))
        exact = inv.get(key, [])
        if exact:
            prob = round(1.0 / len(exact), 4)
            cands = [{"word": w, "posterior": prob, "match": "exact"} for w in exact]
        else:
            relaxed = by_strokes.get(tuple(strokes), [])
            if relaxed:
                prob = round(1.0 / len(relaxed), 4)
                cands = [{"word": w, "posterior": prob, "match": "stroke_only"} for w in relaxed]
            else:
                cands = [{"word": "<UNK>", "posterior": 0.0, "match": "none"}]
        ent = _entropy_bits([c["posterior"] for c in cands])
        decoded.append({
            "pos": pos,
            "strokes": strokes,
            "top_word": cands[0]["word"],
            "entropy_bits": round(ent, 4),
            "confidence": confidence_band(cands[0]["posterior"], ent),
            "candidates": cands,
        })
    return decoded

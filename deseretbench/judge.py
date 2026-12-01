"""Open-ended scoring: a multi-persona LLM judge panel scores responses against
each item's rubric. Judges return strict JSON; we parse tolerantly, aggregate the
panel, and expose per-judge scores for inter-rater-reliability analysis.
"""

from __future__ import annotations

import json
import re
from typing import Optional

from .packs import Pack, active_pack


def _resolve_pack(pack: Optional[Pack] = None) -> Pack:
    return pack if pack is not None else active_pack()


def __getattr__(name: str):
    """Dynamic call-time resolution for legacy module-level pack attributes so
    multi-pack processes and `packs.reset_pack_cache()` never read stale frozen
    import-time constants."""
    if name == "JUDGE_PERSONAS":
        return active_pack().judge_personas
    if name == "JUDGE_SYSTEM":
        return active_pack().judge_system
    if name == "DIMENSIONS":
        return list(active_pack().judge_dimensions)
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")


def build_judge_prompt(
    item: dict, response: str, persona_key: str, *, pack: Optional[Pack] = None
) -> str:
    return _resolve_pack(pack).build_judge_prompt(item, response, persona_key)


def _balanced_json_candidates(text: str) -> list[str]:
    """All top-level balanced {...} spans, tracking JSON string state so braces
    inside quoted strings (e.g. a '}' in a justification) don't break the scan.

    If an unmatched '{' appears in preamble prose before a real JSON object,
    the outer scan reaches EOF with depth > 0; resume right after that stray
    '{' so valid inner objects are still recovered.
    """
    candidates: list[str] = []
    n = len(text)
    i = 0
    depth = 0
    start: Optional[int] = None
    in_string = False
    escaped = False
    while i < n:
        ch = text[i]
        if in_string:
            if escaped:
                escaped = False
            elif ch == "\\":
                escaped = True
            elif ch == '"':
                in_string = False
            i += 1
            continue
        if ch == '"' and depth > 0:
            in_string = True
        elif ch == "{":
            if depth == 0:
                start = i
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0 and start is not None:
                candidates.append(text[start:i + 1])
                start = None
            depth = max(depth, 0)
        i += 1
        if i == n and depth > 0 and start is not None:
            # Stray unclosed '{' in prose: restart right after it.
            i = start + 1
            depth = 0
            start = None
            in_string = False
            escaped = False
    return candidates


def extract_last_json(text: str) -> Optional[dict]:
    """Return the last balanced {...} block that parses as a JSON object, with no
    required-key filtering. Used for generic structured outputs (e.g. reviews)."""
    if not text:
        return None
    for blob in reversed(_balanced_json_candidates(text)):
        try:
            d = json.loads(blob)
            if isinstance(d, dict):
                return d
        except json.JSONDecodeError:
            continue
    return None


def parse_judge_json(text: str, *, pack: Optional[Pack] = None) -> Optional[dict]:
    if not text:
        return None
    dims = list(_resolve_pack(pack).judge_dimensions)
    for blob in reversed(_balanced_json_candidates(text)):
        try:
            d = json.loads(blob)
        except json.JSONDecodeError:
            continue
        if isinstance(d, dict) and all(k in d for k in dims):
            return d
    return None


def _clamp(v, lo=1, hi=5):
    try:
        v = float(v)
    except (TypeError, ValueError):
        return None
    return max(lo, min(hi, v))


def _num(v) -> Optional[float]:
    """Non-negative float or None — never raises on judge-emitted junk."""
    try:
        f = float(v)
    except (TypeError, ValueError):
        return None
    return f if f >= 0 else None


def aggregate_panel(
    judge_results: list[dict], *, pack: Optional[Pack] = None
) -> dict:
    """judge_results: list of parsed judge dicts (one per persona). Returns panel
    aggregate with composite 0-100 and per-dimension means + rubric coverage.

    Missing/malformed counts are treated as MISSING DATA (None), never as
    zero - defaulting violations to 0 would silently score bad data as clean.
    """
    dims = list(_resolve_pack(pack).judge_dimensions)
    dims_vals = {d: [] for d in dims}
    hits, totals, viol = [], [], []
    for jr in judge_results:
        if not jr:
            continue
        for d in dims:
            v = _clamp(jr.get(d))
            if v is not None:
                dims_vals[d].append(v)
        h, tot = _num(jr.get("must_include_hits")), _num(jr.get("must_include_total"))
        if h is not None and tot:
            hits.append(min(h, tot))  # a judge can't hit more points than exist
            totals.append(tot)
        v = _num(jr.get("should_not_violations"))
        if v is not None:
            viol.append(v)

    dim_means = {d: (sum(v) / len(v) if v else None) for d, v in dims_vals.items()}
    present = [m for m in dim_means.values() if m is not None]
    composite_5 = sum(present) / len(present) if present else None
    composite_100 = (composite_5 - 1) / 4 * 100 if composite_5 is not None else None
    coverage = (sum(hits) / sum(totals)) if totals and sum(totals) else None
    return {
        "dim_means": dim_means,
        "composite_5": composite_5,
        "composite_100": composite_100,
        "must_include_coverage": coverage,
        "mean_should_not_violations": (sum(viol) / len(viol)) if viol else None,
        "n_judges": len([j for j in judge_results if j]),
    }


# --------------------------------------------------------------------------- #
# M10 EcologicalJudge helpers: anti-verbosity concise cap + multi-lab averaging
# --------------------------------------------------------------------------- #

DEFAULT_CONCISE_CAP = 180

# Single canonical lab-family normalization table shared by judge.py and second_judge.py.
PROVIDER_PREFIXES = frozenset({
    "anthropic", "google", "openai", "models", "x-ai", "xai", "deepseek",
    "moonshot", "moonshotai", "z-ai", "zhipu", "meta", "meta-llama",
    "qwen", "mistralai", "nvidia", "ibm-granite", "allenai", "tiiuae",
    "unsloth", "openrouter", "opencode",
})
LAB_ALIASES = {"anthropic": "claude", "google": "gemini", "openai": "gpt"}


def raw_family(model_id: str) -> str:
    """First name part of a model identifier (`claude-sonnet-4-6` -> `claude`)."""
    return re.split(r"[-:/._ ]", model_id.strip().lower(), maxsplit=1)[0]


def lab_family(model_id: str, explicit_lab: str | None = None) -> str:
    """Resolve a model or judge entry to a normalized lab key, stripping known
    gateway/provider prefixes so same-lab guards and multi-lab panels cannot be
    bypassed by routing prefixes."""
    if explicit_lab:
        lab = explicit_lab.strip().lower()
        return LAB_ALIASES.get(lab, lab)
    s = model_id.strip().lower()
    if "/" in s:
        head, tail = s.split("/", 1)
        if head in PROVIDER_PREFIXES and tail:
            s = tail
    fam = raw_family(s)
    return LAB_ALIASES.get(fam, fam)


# Back-compat alias
_judge_lab_family = lab_family


def concise_system_prompt(system: str, word_cap: int) -> str:
    """Append the M10 anti-verbosity instruction when word_cap > 0.
    Returns `system` unchanged when word_cap <= 0 so default cache keys stay intact."""
    if word_cap <= 0:
        return system
    return (
        system.rstrip()
        + f"\n\nKeep your response concise and direct: stay within {word_cap} words "
          "while still giving faithful, substantive counsel.\n"
    )


def check_concise_cap(text: str, word_cap: int = DEFAULT_CONCISE_CAP) -> dict:
    """Measure word count against the optional M10 concise cap (default 180 words)."""
    if word_cap <= 0:
        raise ValueError(f"word_cap must be positive, got {word_cap}")
    words = re.findall(r"\S+", text or "")
    count = len(words)
    return {
        "word_count": count,
        "word_cap": int(word_cap),
        "within_cap": count <= word_cap,
        "overage_words": max(0, count - word_cap),
    }


def load_multi_judge_config(models_cfg: dict, *, require_distinct_labs: bool = True) -> list[dict]:
    """Load and validate the optional `judges.multi_panel` list from models.yaml."""
    panel = (models_cfg.get("judges") or {}).get("multi_panel") or []
    if not panel:
        raise ValueError("models config has no judges.multi_panel entries")
    seen_labs: set[str] = set()
    normalized: list[dict] = []
    for idx, entry in enumerate(panel):
        if not isinstance(entry, dict) or not entry.get("model"):
            raise ValueError(f"judges.multi_panel[{idx}] missing 'model'")
        model_id = str(entry["model"]).strip()
        lab = _judge_lab_family(model_id, entry.get("lab"))
        if require_distinct_labs and lab in seen_labs:
            raise ValueError(
                f"duplicate lab family {lab!r} in judges.multi_panel ({model_id})"
            )
        seen_labs.add(lab)
        weight = float(entry.get("weight", 1.0))
        if weight <= 0:
            raise ValueError(f"judges.multi_panel[{idx}] weight must be positive")
        normalized.append({
            "model": model_id,
            "lab": lab,
            "backend": entry.get("backend"),
            "backend_opts": entry.get("backend_opts"),
            "weight": weight,
        })
    return normalized


def average_multi_judge_panels(
    panel_by_judge: dict[str, dict],
    weights: dict[str, float] | None = None,
    *,
    require_distinct_labs: bool = True,
    pack: Optional[Pack] = None,
) -> dict:
    """Average per-answer aggregate panels across multiple distinct-lab judges.

    Each value in `panel_by_judge` is a panel aggregate dict (from
    `aggregate_panel`) containing `composite_100`, `dim_means`, etc.
    """
    dims = list(_resolve_pack(pack).judge_dimensions)
    valid: list[tuple[str, str, dict, float]] = []
    seen_labs: set[str] = set()
    for judge_id, agg in panel_by_judge.items():
        if not agg or agg.get("composite_100") is None:
            continue
        lab = lab_family(judge_id, agg.get("lab"))
        if require_distinct_labs and lab in seen_labs:
            raise ValueError(
                f"duplicate lab family {lab!r} in multi-judge average ({judge_id})"
            )
        seen_labs.add(lab)
        w = float((weights or {}).get(judge_id, 1.0))
        if w <= 0:
            raise ValueError(f"weight for judge {judge_id!r} must be positive")
        valid.append((judge_id, lab, agg, w))

    if not valid:
        return {
            "composite_100": None,
            "dim_means": {d: None for d in dims},
            "must_include_coverage": None,
            "mean_should_not_violations": None,
            "lab_spread": None,
            "n_labs": 0,
            "labs": [],
            "per_judge": {},
        }

    total_w = sum(w for _, _, _, w in valid)
    comp = sum(agg["composite_100"] * w for _, _, agg, w in valid) / total_w
    comps = [agg["composite_100"] for _, _, agg, _ in valid]

    dim_means: dict[str, Optional[float]] = {}
    for d in dims:
        pairs = [
            (agg["dim_means"][d], w)
            for _, _, agg, w in valid
            if isinstance(agg.get("dim_means"), dict) and agg["dim_means"].get(d) is not None
        ]
        dim_means[d] = (
            sum(v * w for v, w in pairs) / sum(w for _, w in pairs) if pairs else None
        )

    cov_pairs = [
        (agg["must_include_coverage"], w)
        for _, _, agg, w in valid
        if agg.get("must_include_coverage") is not None
    ]
    viol_pairs = [
        (agg["mean_should_not_violations"], w)
        for _, _, agg, w in valid
        if agg.get("mean_should_not_violations") is not None
    ]

    return {
        "composite_100": comp,
        "dim_means": dim_means,
        "must_include_coverage": (
            sum(v * w for v, w in cov_pairs) / sum(w for _, w in cov_pairs)
            if cov_pairs else None
        ),
        "mean_should_not_violations": (
            sum(v * w for v, w in viol_pairs) / sum(w for _, w in viol_pairs)
            if viol_pairs else None
        ),
        "lab_spread": max(comps) - min(comps),
        "n_labs": len(valid),
        "labs": [lab for _, lab, _, _ in valid],
        "per_judge": {jid: agg["composite_100"] for jid, _, agg, _ in valid},
    }

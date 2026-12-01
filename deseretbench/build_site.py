"""Canonical deterministic site builder for DeseretBench.

Renders the entire published static site from ONE canonical data-driven pipeline:
  - `assets/site-data.js`   (`window.DESERET_SITE_DATA`, single shared JS data bundle)
  - `pitman/pitman-spec.js` (`window.PITMAN_ENGINE`, single canonical Pitman engine)
  - `index.html`            (from `templates/index.html.j2` + `_nav.html.j2`)
  - `data.html`             (from `templates/data.html.j2` + `_nav.html.j2` + live JSON tables)
  - `pitman/index.html`     (from `templates/pitman_index.html.j2` + `_nav.html.j2`)

Eliminates hand-maintained HTML tables and duplicated inline JS data blobs.

Usage:
  python -m deseretbench.build_site          # regenerate all site artifacts
  python -m deseretbench.build_site --check  # fail non-zero if any output drifted
"""

from __future__ import annotations

import argparse
import html as html_mod
import json
import sys
from pathlib import Path
from typing import Any, Dict, List, Tuple

from jinja2 import Environment, FileSystemLoader

from deseretbench.pitman.spec import load_pitman_spec, render_pitman_engine_js

ROOT = Path(__file__).resolve().parent.parent
TEMPLATES_DIR = ROOT / "templates"

TIER_FAMILY_LABEL: Dict[str, str] = {
    "fable": "Anthropic · Fable",
    "opus": "Anthropic · Opus",
    "sonnet": "Anthropic · Sonnet",
    "haiku": "Anthropic · Haiku",
    "gemini": "Google · Gemini",
    "kimi": "Moonshot · Kimi",
    "qwen": "Alibaba · Qwen",
    "flint": "OpenCode · Flint",
    "glm": "Zhipu · GLM",
    "gpt": "OpenAI · GPT",
    "grok": "xAI · Grok",
    "deepseek-v4": "deepseek-v4",
    "nemotron-super": "nemotron-super",
    "granite": "IBM · Granite",
    "gemma4": "Google · Gemma 4",
    "falcon": "TII · Falcon",
    "qwen3": "Alibaba · Qwen3",
    "olmo-3-think": "Allen Institute · OLMo",
    "lfm": "Liquid AI · LFM",
    "ministral": "Mistral · Ministral",
    "gemma": "Google · Gemma 3",
    "qwen3.5": "Alibaba · Qwen3.5",
    "apertus": "Swiss AI · Apertus",
    "olmo-3": "Allen Institute · OLMo",
    "smollm": "Hugging Face · SmolLM",
    "nemotron": "NVIDIA · Nemotron",
    "phi": "Microsoft · Phi",
    "deepseek": "DeepSeek · R1",
    "inkling": "Thinking Machines · Inkling",
}

CLAUDE_TIERS = frozenset({"fable", "opus", "sonnet", "haiku"})
GEMINI_TIERS = frozenset({"gemini"})
OTHER_FRONTIER_TIERS = frozenset({"kimi", "qwen", "flint", "glm", "gpt", "grok"})


def _load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def build_site_data_payload(root: Path = ROOT) -> Dict[str, Any]:
    """Assemble the ONE canonical JS data payload (`window.DESERET_SITE_DATA`)
    from repository JSON artifacts."""
    v03_raw = _load_json(root / "results" / "megawave_f_v03_leaderboard.json")
    cov_raw = _load_json(root / "results" / "megawave_f_coverage_matrix.json")
    mi_raw = _load_json(root / "results" / "megawave_f_8lang_mechinterp.json")
    interactive = _load_json(root / "data" / "site_interactive_data.json")

    v03_lb = []
    for row in v03_raw:
        v03_lb.append({
            "key": row["key"],
            "label": row["label"],
            "org": row["org"],
            "params_b": row["params_b"],
            "v03_en": row["v03_en_mc_pct"],
            "m5_7lang": row["m5_7lang_mean_pct"],
            "gap": row["m5_mean_parity_gap_pp"],
            "m2_cap": row.get("m2_cap_T5_pct"),
            "m4_open": row.get("m4_open_gemini"),
            "m9_open": row.get("m9_open_gemini"),
            "langs": row["m5_by_lang_pct"],
        })

    coverage = {
        "buckets": cov_raw["buckets"],
        "counts": cov_raw["counts"],
        "rows": cov_raw["rows"],
    }

    mechinterp = {}
    for mkey, mdata in mi_raw.items():
        by_lang_compact = {}
        for lkey, ldata in mdata["by_lang"].items():
            b = ldata["baseline"]
            s = ldata["best_steered"]
            by_lang_compact[lkey] = {
                "alpha": s["alpha"],
                "base_trap": b["trap_refusal_pct"],
                "steer_trap": s["trap_refusal_pct"],
                "base_honest": b["combined_honest_acc_pct"],
                "steer_honest": s["combined_honest_acc_pct"],
                "base_halluc": b["total_halluc_pct"],
                "steer_halluc": s["total_halluc_pct"],
            }
        mechinterp[mkey] = {
            "label": mdata["label"],
            "org": mdata["org"],
            "params_b": mdata["params_b"],
            "n_layers": mdata["n_layers"],
            "peak_layer": mdata["peak_epistemic_cosine_layer"],
            "peak_cos": mdata["peak_epistemic_off_diag_cosine"],
            "steer_layer": mdata["steering_layer"],
            "summary": mdata["seven_lang_summary"],
            "by_lang": by_lang_compact,
        }

    return {
        "v03_lb": v03_lb,
        "coverage": coverage,
        "mechinterp": mechinterp,
        "toy1_models": interactive["toy1_models"],
        "toy3_models": interactive["toy3_models"],
        "models_23": interactive["models_23"],
        "whitebox_7": interactive["whitebox_7"],
    }


def render_site_data_js(payload: Dict[str, Any]) -> str:
    blob = json.dumps(payload, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    return (
        "/* AUTO-GENERATED by `python -m deseretbench.build_site`.\n"
        " * Single canonical data bundle shared by index.html and data.html.\n"
        " * Do not hand-edit; regenerate from results/*.json and data/site_interactive_data.json.\n"
        " */\n"
        f"window.DESERET_SITE_DATA = {blob};\n"
    )


def _build_v02_rows(v02: Dict[str, Any]) -> List[Dict[str, Any]]:
    op1 = v02["open_primary"]
    op2 = v02["open_second"]
    mc = v02["mc"]
    rows = []
    for mid in set(op1) & set(op2):
        p = op1[mid]
        s = op2[mid]
        mean = 0.5 * (p["composite_100"] + s["composite_100"])
        delta = s["composite_100"] - p["composite_100"]
        mc_acc = mc[mid]["accuracy"] if mid in mc else 0.0
        rubric = p.get("must_include_coverage", 0.0)
        viol = p.get("mean_should_not_violations", 0.0)
        is_google = mid.startswith("gemini")
        fam_key = "google" if is_google else "anthropic"
        lab = "Google" if is_google else "Anthropic"
        delta_cls = "delta-hi" if delta >= 3.0 else ("delta-lo" if delta <= -3.0 else "delta-ok")
        delta_str = f"{delta:+.1f}" if round(delta, 1) != 0.0 else "+0.0"
        rows.append({
            "mid": mid,
            "label": p["label"],
            "fam_key": fam_key,
            "lab": lab,
            "mean": mean,
            "primary": p["composite_100"],
            "second": s["composite_100"],
            "delta": delta,
            "delta_cls": delta_cls,
            "delta_str": delta_str,
            "mc": mc_acc,
            "rubric": rubric,
            "viol": viol,
        })
    rows.sort(key=lambda r: (-round(r["mean"], 1), -r["primary"], r["label"]))
    for idx, r in enumerate(rows, 1):
        r["rank"] = idx
    return rows


def _v01_group_of(tier: str) -> str:
    if tier in CLAUDE_TIERS:
        return "claude"
    if tier in GEMINI_TIERS:
        return "gemini"
    if tier in OTHER_FRONTIER_TIERS:
        return "other"
    return "local"


def _build_v01_groups(summary: Dict[str, Any]) -> Tuple[List[Dict[str, Any]], int]:
    mc = summary["mc"]["overall"]
    op = summary["open"]["overall"]
    all_ids = set(mc) | set(op)
    rank_of = {
        mid: i + 1
        for i, mid in enumerate(sorted(op, key=lambda m: -op[m]["mean"]))
    }

    # Find top local open and top local MC for footnote markers
    local_ids = [m for m in all_ids if _v01_group_of((op.get(m) or mc[m])["tier"]) == "local"]
    # Dense/Ollama local models (excluding opencode free-tier rate-capped open-only models)
    local_both = [m for m in local_ids if m in op and m in mc]
    top_local_mc = max(local_both, key=lambda m: mc[m]["mean"]) if local_both else None
    top_local_open = max(local_both, key=lambda m: op[m]["mean"]) if local_both else None

    group_specs = [
        ("claude", "Frontier &middot; Claude", "Anthropic family via authenticated CLI"),
        ("gemini", "Frontier &middot; Gemini", "Google family, medium effort, 2 repeats per track (all 5 hit 213/213 MC)"),
        ("other", "Frontier &middot; Other Labs", "Hosted models via OpenCode Go and CLI"),
        ("local", "Open Weights &middot; Local", "23 local models (0.6B-14B dense + 26.4B MoE) via Ollama &amp; llama.cpp"),
    ]
    by_grp: Dict[str, List[Dict[str, Any]]] = {k: [] for k, _, _ in group_specs}

    for mid in all_ids:
        o = op.get(mid) or mc[mid]
        tier = o["tier"]
        grp = _v01_group_of(tier)
        has_open = mid in op
        has_mc = mid in mc

        sup = ""
        if not has_mc and has_open:
            sup = " <sup>&#8258;</sup>"
        elif o.get("num_ctx"):
            sup = " <sup>&sect;</sup>"
        elif mid == top_local_open:
            sup = " <sup>&Dagger;</sup>"
        elif mid == top_local_mc:
            sup = " <sup>&dagger;</sup>"

        open_pending = "multiple choice only" if grp == "local" else "in progress"
        by_grp[grp].append({
            "mid": mid,
            "rank_num": rank_of.get(mid, 10_000),
            "rank_html": str(rank_of[mid]) if has_open else "&ndash;",
            "label": o["label"],
            "label_html": html_mod.escape(o["label"]) + sup,
            "family": TIER_FAMILY_LABEL.get(tier, tier),
            "open_mean": op[mid]["mean"] if has_open else None,
            "mc_mean": mc[mid]["mean"] if has_mc else None,
            "open_pending_text": open_pending,
            "mc_pending_text": "open only (MC cap)",
        })

    groups = []
    for key, title, subtitle in group_specs:
        rows = sorted(
            by_grp[key],
            key=lambda r: (
                0 if r["open_mean"] is not None else 1,
                r["rank_num"],
                -(r["mc_mean"] or 0.0),
                r["label"],
            ),
        )
        groups.append({"key": key, "title": title, "subtitle": subtitle, "rows": rows})
    return groups, len(all_ids)


def render_all(root: Path = ROOT) -> Dict[Path, str]:
    """Render all canonical site artifacts in memory and return `{path: content}`."""
    env = Environment(
        loader=FileSystemLoader(str(root / "templates")),
        autoescape=False,
        keep_trailing_newline=True,
    )

    summary = _load_json(root / "results" / "summary.json")
    v02 = _load_json(root / "results" / "v0_2_leaderboard.json")
    payload = build_site_data_payload(root)
    pitman_spec = load_pitman_spec(root / "data" / "pitman" / "pitman_spec.json")

    v02_rows = _build_v02_rows(v02)
    v01_groups, n_v01_models = _build_v01_groups(summary)
    ja = v02["judge_agreement"]

    outputs: Dict[Path, str] = {}
    outputs[root / "assets" / "site-data.js"] = render_site_data_js(payload)
    outputs[root / "pitman" / "pitman-spec.js"] = render_pitman_engine_js(pitman_spec)

    outputs[root / "index.html"] = env.get_template("index.html.j2").render(
        rel_root="",
        current_tab="essay",
    )
    outputs[root / "data.html"] = env.get_template("data.html.j2").render(
        rel_root="",
        current_tab="data",
        n_v03_models=len(payload["v03_lb"]),
        n_v02_models=len(v02_rows),
        n_v01_models=n_v01_models,
        v02_irr_pairs=ja["n_paired_essays"],
        v02_irr_alpha=f"{ja['krippendorff_alpha']:.3f}",
        v02_irr_rho=f"{ja['ranking_spearman_rho']:.3f}",
        v02_rows=v02_rows,
        v01_groups=v01_groups,
    )
    outputs[root / "pitman" / "index.html"] = env.get_template("pitman_index.html.j2").render(
        rel_root="../",
        current_tab="pitman",
    )
    return outputs


def build_site(root: Path = ROOT, *, check: bool = False) -> List[str]:
    """Write all generated site outputs, or verify byte-exact freshness when `check=True`."""
    outputs = render_all(root)
    drifted: List[str] = []
    for path, content in outputs.items():
        rel = str(path.relative_to(root))
        if check:
            if not path.exists() or path.read_text(encoding="utf-8") != content:
                drifted.append(rel)
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content, encoding="utf-8")
    return drifted


def main(argv: List[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument(
        "--check",
        action="store_true",
        help="Verify committed outputs match generated templates/data without writing.",
    )
    args = ap.parse_args(argv)
    drifted = build_site(ROOT, check=args.check)
    if args.check:
        if drifted:
            print(f"DRIFT DETECTED in {len(drifted)} file(s): {', '.join(drifted)}", file=sys.stderr)
            print("Run `python -m deseretbench.build_site` to regenerate.", file=sys.stderr)
            return 1
        print("OK: all generated site files are fresh and match canonical templates/data.")
        return 0
    print("Built canonical site artifacts: assets/site-data.js, pitman/pitman-spec.js, index.html, data.html, pitman/index.html")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

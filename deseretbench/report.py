"""Generate the DeseretBench leaderboard report from results/summary.json.

Outputs:
  reports/figures/radar_dimensions.png   (per-model MC dimension radar)
  reports/figures/difficulty_bars.png    (MC accuracy by difficulty tier)
  reports/figures/overall_ci.png         (overall MC accuracy with 95% CI)
  reports/figures/generational.png       (MC within-tier generational progression)
  reports/figures/open_overall_ci.png    (open-ended composite with 95% CI)
  reports/figures/open_generational.png  (open-ended within-tier progression)
  reports/figures/mc_vs_open.png         (MC vs open-ended, all models)
  reports/figures/scaling_by_size.png    (score vs parameter count, local cohort)
  reports/RESULTS.md                     (auto tables incl. pairwise significance)
  reports/leaderboard.html               (static site)
"""

from __future__ import annotations

import argparse
import html as html_mod
import json
import math
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.colors import LinearSegmentedColormap  # noqa: E402
import numpy as np  # noqa: E402

from .packs import Pack, active_pack  # noqa: E402

# Sequential colormap for the many-model figures (radar, difficulty bars), where
# each model needs a distinct hue along the rank order. Spans the territorial
# palette — deep oxblood through honey and sage to navy — so a 23-line chart
# stays on-brand instead of dropping matplotlib's purple-anchored viridis onto
# the warm home-page canvas.
SEQ_CMAP = LinearSegmentedColormap.from_list(
    "territorial", ["#6f2416", "#a83e2b", "#bd8228", "#c9a24a", "#6c7a53", "#33456b"])

# Territorial canvas — the figures are embedded both here and on the home page,
# whose background is warm paper (--paper #f4ead6). Matching the matplotlib
# facecolor lets each PNG sit *in* the page instead of floating on a white card.
# Cosmetic only; nothing in the data or stats path reads these.
plt.rcParams.update({
    "figure.facecolor": "#f4ead6",
    "figure.edgecolor": "#f4ead6",
    "axes.facecolor": "#faf3e4",
    "savefig.facecolor": "#f4ead6",
    "savefig.edgecolor": "#f4ead6",
    "text.color": "#2a2018",
    "axes.labelcolor": "#2a2018",
    "axes.titlecolor": "#2a2018",
    "axes.edgecolor": "#8a7455",
    "xtick.color": "#5b4a37",
    "ytick.color": "#5b4a37",
    "grid.color": "#d9c49b",
    "legend.facecolor": "#faf3e4",
    "legend.edgecolor": "#caae7c",
    "font.family": "serif",
})

ROOT = Path(__file__).resolve().parent.parent

def _resolve_pack(pack: Pack | None = None) -> Pack:
    return pack if pack is not None else active_pack()


def _reports_dir(pack: Pack | None = None) -> Path:
    return ROOT / _resolve_pack(pack).reports_dir


def _fig_dir(pack: Pack | None = None) -> Path:
    return _reports_dir(pack) / "figures"


def __getattr__(name: str):
    """Dynamic call-time resolution for legacy pack-derived module attributes so
    multi-pack processes and `packs.reset_pack_cache()` never read frozen globals."""
    p = active_pack()
    if name == "TITLE":
        return p.report_title
    if name == "BLURB":
        return p.report_blurb
    if name == "REPORTS":
        return ROOT / p.reports_dir
    if name == "FIG":
        return ROOT / p.reports_dir / "figures"
    if name == "DIM_ORDER":
        return list(p.dim_order)
    if name == "DIM_SHORT":
        return dict(p.dim_short)
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")


DIFF_ORDER = ["basic", "intermediate", "advanced", "expert"]
TIER_COLOR = {"fable": "#7a4e6d", "opus": "#9a681c", "sonnet": "#33456b",
              "haiku": "#8a2f1e",
              # local open-weights tiers (one per model family; generation =
              # parameter count in B, so per-tier lines read as scaling curves).
              # Warm, earthy hues that stay legible on the paper canvas.
              "qwen3": "#a83e2b", "gemma": "#2f6f6a", "phi": "#6b4a34",
              "smollm": "#a35d7a", "deepseek": "#55606b",
              # 2026 additions (ADR-0013). Newer generations keep a hue close to
              # their predecessor so qwen3/qwen3.5 (terracottas) and gemma/gemma4
              # (teals) read as kin.
              "qwen3.5": "#c9663f", "gemma4": "#5a9e97", "granite": "#7d7a2c",
              "ministral": "#c07a1e", "nemotron": "#5f7d1f",
              # Box cohort (2026-11-08).
              "olmo-3": "#3f6f9e", "olmo-3-think": "#7fa3c7",
              "falcon": "#9e4f8a", "apertus": "#b5894a", "lfm": "#4f8a4a",
              # Hosted cohort (2026-08-29, backend openai_compat via OpenCode).
              # tier = model family, generation = version (the Claude
              # convention — parameter counts aren't published). Hosted Qwen
              # keeps the terracotta family so it reads as kin to qwen3/qwen3.5.
              "kimi": "#1d5c8c", "qwen": "#d98a5b", "glm": "#7a5c9e",
              "grok": "#4d4d4d", "gpt": "#1f8f6a", "gemini": "#4a8ed9",
              "minimax": "#b0403f",
              # Inkling 2 Mini (2026-11-20, local llama.cpp, MC only). Not in
              # SIZED_TIERS: a mixture of experts' total count (26.4B, ~3.4B
              # active) is not comparable with the dense models on that axis.
              "inkling": "#8c6bb1",
              # CLI cohort additions (agy + opencode; not in SIZED_TIERS).
              "gpt-oss": "#2e7d67", "deepseek-v4": "#3d4f63",
              "nemotron-super": "#4a6b1a", "flint": "#6e5a4f"}
TIER_ORDER = ("fable", "opus", "sonnet", "haiku",
              "qwen3", "qwen3.5", "gemma", "gemma4", "phi", "smollm",
              "deepseek", "granite", "ministral", "nemotron",
              "olmo-3", "olmo-3-think", "falcon", "apertus", "lfm",
              "kimi", "qwen", "glm", "grok", "gpt", "gpt-oss", "gemini",
              "deepseek-v4", "nemotron-super", "flint", "minimax", "inkling")


def tier_color(tier: str) -> str:
    """Colour for a tier, never raising. A cohort can gain a family at any time
    (ADR-0013 added five at once); an unmapped tier must degrade to grey rather
    than crash report generation half-way through rendering."""
    return TIER_COLOR.get(tier, "#888")


def _ordered_models(overall):
    return [mid for mid, _ in sorted(overall.items(),
                                     key=lambda kv: -(kv[1]["mean"] or 0))]


CTX_MARK = "§"


def row_label(o: dict) -> str:
    """A model's label for a results table. A row measured under its own context
    window carries the mark and the window size beside the name."""
    if o.get("num_ctx"):
        return f"{o['label']} {CTX_MARK} (context {o['num_ctx']:,})"
    return o["label"]


def ctx_note(overall: dict) -> str:
    """The line under a table explaining the mark; empty when no row has it."""
    if not any(o.get("num_ctx") for o in overall.values()):
        return ""
    return (f"\n_{CTX_MARK} Measured with its own context window (tokens, shown "
            "beside the name), smaller than the window every other local model "
            "ran with: the model does not fit the test card at the shared size. "
            "Every item still fits the smaller window whole, and the window is "
            "the only setting that differs._\n")


def _fmt(v, spec=".3f", none="–"):
    return format(v, spec) if v is not None else none


# Explicit within-generation progression order for same-generation model suites
# so Gemini 4 plots in capability order (Hydrogen -> Argon -> Carbon -> Neon)
# instead of alphabetical order.
_GEN_SUBORDER = {
    "gemini-4-hydrogen-medium": 1,
    "gemini-4-argon-medium": 2,
    "gemini-4-carbon-medium": 3,
    "gemini-4-neon-medium": 4,
}


def _gen_sort_key(kv):
    mid, o = kv
    return (o.get("generation") or 0, _GEN_SUBORDER.get(mid, 0), o["label"])


def _repel_y(ys: list[float], min_gap: float, lo: float, hi: float) -> list[float]:
    """Greedy monotone vertical spacing so adjacent text labels never collide."""
    if not ys:
        return []
    order = sorted(range(len(ys)), key=lambda i: ys[i])
    pos = [ys[i] for i in order]
    # forward pass: push up to maintain min_gap
    for k in range(1, len(pos)):
        if pos[k] - pos[k - 1] < min_gap:
            pos[k] = pos[k - 1] + min_gap
    # clamp top and pull down
    if pos[-1] > hi:
        pos[-1] = hi
        for k in range(len(pos) - 2, -1, -1):
            if pos[k + 1] - pos[k] < min_gap:
                pos[k] = pos[k + 1] - min_gap
    if pos[0] < lo:
        pos[0] = lo
        for k in range(1, len(pos)):
            if pos[k] - pos[k - 1] < min_gap:
                pos[k] = pos[k - 1] + min_gap
    out = [0.0] * len(ys)
    for k, idx in enumerate(order):
        out[idx] = pos[k]
    return out


def radar(summary, *, pack: Pack | None = None, fig_dir: Path | None = None):
    p = _resolve_pack(pack)
    dim_order = list(p.dim_order)
    dim_short = dict(p.dim_short)
    title = p.report_title
    fdir = fig_dir or _fig_dir(p)
    mc = summary["mc"]
    overall = mc["overall"]
    models = _ordered_models(overall)
    angles = np.linspace(0, 2 * np.pi, len(dim_order), endpoint=False).tolist()
    angles += angles[:1]
    fig = plt.figure(figsize=(9.5, 6.8))
    ax = plt.subplot(111, polar=True)
    # With 12+ models, plotting every polygon at full opacity with a 45-row legend
    # turns into unreadable mud. Plot the full cohort faintly as an envelope and
    # highlight a clean representative set spanning top frontier, Gemini, and local tiers.
    if len(models) > 12:
        preferred = [
            "claude-fable-5-1", "gemini-4-neon-medium", "gemma4-12b:q4_0",
            "granite4.2:8b", "qwen3:4b-instruct", "gemma3:4b",
            "smollm2:1.7b", "gemma3:1b", "deepseek-r1:1.5b",
        ]
        featured = [m for m in preferred if m in overall]
        if len(featured) < 6:
            idxs = np.linspace(0, len(models) - 1, min(8, len(models)), dtype=int)
            featured = [models[i] for i in dict.fromkeys(idxs)]
        feat_set = set(featured)
        for mid in models:
            if mid in feat_set:
                continue
            vals = [(mc["by_dimension"].get(mid, {}).get(d) or {}).get("mean") for d in dim_order]
            vals = [v if v is not None else np.nan for v in vals]
            vals += vals[:1]
            ax.plot(angles, vals, color="#b8a58a", linewidth=0.7, alpha=0.28)
        cmap = SEQ_CMAP(np.linspace(0, 0.95, len(featured)))
        for mid, col in zip(featured, cmap):
            vals = [(mc["by_dimension"].get(mid, {}).get(d) or {}).get("mean") for d in dim_order]
            vals = [v if v is not None else np.nan for v in vals]
            vals += vals[:1]
            c = tier_color(overall[mid]["tier"]) if mid == "gemini-4-neon-medium" else col
            ax.plot(angles, vals, label=overall[mid]["label"], color=c, linewidth=2.2)
            ax.fill(angles, vals, color=c, alpha=0.06)
        subtitle = f"{title}: MC accuracy by dimension ({len(models)} models; {len(featured)} highlighted)"
    else:
        cmap = SEQ_CMAP(np.linspace(0, 0.95, len(models)))
        for mid, col in zip(models, cmap):
            vals = []
            for d in dim_order:
                cell = mc["by_dimension"].get(mid, {}).get(d)
                vals.append(cell["mean"] if cell and cell["mean"] is not None else np.nan)
            vals += vals[:1]
            ax.plot(angles, vals, label=overall[mid]["label"], color=col, linewidth=2)
            ax.fill(angles, vals, color=col, alpha=0.05)
        subtitle = f"{title}: MC accuracy by dimension"
    ax.set_xticks(angles[:-1])
    ax.set_xticklabels([dim_short[d] for d in dim_order], fontsize=10)
    ax.set_ylim(0, 1.03)
    ax.set_title(subtitle, fontsize=12, pad=22)
    ax.legend(loc="center left", bbox_to_anchor=(1.18, 0.5), fontsize=8.5, frameon=True)
    fig.tight_layout()
    fig.savefig(fdir / "radar_dimensions.png", dpi=140, bbox_inches="tight")
    plt.close(fig)


def difficulty_bars(summary, *, pack: Pack | None = None, fig_dir: Path | None = None):
    p = _resolve_pack(pack)
    fdir = fig_dir or _fig_dir(p)
    mc = summary["mc"]
    overall = mc["overall"]
    models = _ordered_models(overall)
    x = np.arange(len(DIFF_ORDER))
    w = 0.82 / max(1, len(models))
    fig, ax = plt.subplots(figsize=(11, 5.4))
    cmap = SEQ_CMAP(np.linspace(0, 0.95, len(models)))
    for k, (mid, col) in enumerate(zip(models, cmap)):
        vals = [(mc["by_difficulty"].get(mid, {}).get(d) or {}).get("mean") for d in DIFF_ORDER]
        vals = [v if v is not None else np.nan for v in vals]
        ax.bar(x + k * w, vals, w, label=overall[mid]["label"], color=col)
    ax.set_xticks(x + 0.41 - w / 2)
    ax.set_xticklabels([d.capitalize() for d in DIFF_ORDER], fontsize=10)
    ax.set_ylabel("Accuracy")
    ax.set_ylim(0, 1.03)
    ax.set_title(f"{p.report_title}: MC accuracy by difficulty tier ({len(models)} models, ordered by overall MC)")
    ax.grid(axis="y", alpha=0.3)
    ncol = 5 if len(models) > 20 else 3
    ax.legend(fontsize=7.2, ncol=ncol, loc="upper center", bbox_to_anchor=(0.5, -0.11),
              frameon=True, columnspacing=0.9, handlelength=1.2)
    fig.tight_layout()
    fig.savefig(fdir / "difficulty_bars.png", dpi=140, bbox_inches="tight")
    plt.close(fig)


def overall_ci(summary, *, pack: Pack | None = None, fig_dir: Path | None = None):
    p = _resolve_pack(pack)
    fdir = fig_dir or _fig_dir(p)
    mc = summary["mc"]
    overall = mc["overall"]
    models = [m for m in _ordered_models(overall)
              if overall[m]["mean"] is not None][::-1]
    means = [overall[m]["mean"] for m in models]
    los = [overall[m]["mean"] - overall[m]["lo"] for m in models]
    his = [overall[m]["hi"] - overall[m]["mean"] for m in models]
    labels = [overall[m]["label"] for m in models]
    cols = [tier_color(overall[m]["tier"]) for m in models]
    h = max(4.8, 0.24 * len(models) + 1.3)
    fig, ax = plt.subplots(figsize=(9.8, h))
    y = np.arange(len(models))
    ax.barh(y, means, xerr=[los, his], color=cols, alpha=0.88, capsize=2.8, height=0.72)
    for yi, mid, m in zip(y, models, means):
        ax.text(overall[mid]["hi"] + 0.012, yi, f"{m:.3f}", va="center", fontsize=8)
    ax.set_yticks(y)
    ax.set_yticklabels(labels, fontsize=8.5)
    ax.set_ylim(-0.7, len(models) - 0.3)
    ax.set_xlim(0, 1.09)
    ax.set_xlabel("Overall MC accuracy (95% bootstrap CI)")
    ax.set_title(f"{p.report_title}: overall MC leaderboard ({len(models)} models)")
    ax.grid(axis="x", alpha=0.3)
    fig.tight_layout()
    fig.savefig(fdir / "overall_ci.png", dpi=140, bbox_inches="tight")
    plt.close(fig)


def generational(summary, *, pack: Pack | None = None, fig_dir: Path | None = None):
    fdir = fig_dir or _fig_dir(pack)
    mc = summary["mc"]
    overall = mc["overall"]
    fig, ax = plt.subplots(figsize=(13.5, 5.6))
    for tier in TIER_ORDER:
        ms = [(mid, o) for mid, o in overall.items()
              if o["tier"] == tier and o["mean"] is not None]
        ms.sort(key=_gen_sort_key)
        if not ms:
            continue
        xs = [o["label"] for _, o in ms]
        ys = [o["mean"] for _, o in ms]
        err = [[o["mean"] - o["lo"] for _, o in ms], [o["hi"] - o["mean"] for _, o in ms]]
        ax.errorbar(xs, ys, yerr=err, marker="o", capsize=3.5, label=tier.capitalize(),
                    color=tier_color(tier), linewidth=2.2, markersize=5.5)
    ax.set_ylabel("Overall MC accuracy")
    ax.set_ylim(0.45, 1.03)
    ax.set_title("MC accuracy progression within family (x is categorical; tiers do not share a scale)")
    ax.grid(alpha=0.3)
    ax.tick_params(axis="x", labelrotation=45, labelsize=8)
    for lbl in ax.get_xticklabels():
        lbl.set_horizontalalignment("right")
    ax.legend(fontsize=7.5, ncol=7, loc="upper center", bbox_to_anchor=(0.5, -0.34),
              frameon=True, columnspacing=1.0, handlelength=1.5)
    fig.tight_layout()
    fig.savefig(fdir / "generational.png", dpi=140, bbox_inches="tight")
    plt.close(fig)


#: families whose `generation` field is a parameter count in billions, so a
#: numeric size axis is meaningful for them. Claude tiers carry a release
#: generation (4.5, 5.0) in the same field and have no published parameter
#: count — plotting the two on one numeric axis would put Qwen3 4B (4.0B
#: parameters) next to Opus 4.5 (a version number) as though they were
#: comparable quantities. They are not, so size plots use these tiers only.
# Local families whose `generation` field is a parameter count, so they can be
# placed on a size axis. Matched by EXACT tier equality below — a family missing
# here is silently dropped from the figure, so new cohort entries must be added.
# Single-size families (granite, ministral, nemotron, gemma4) plot as one point
# rather than a curve; that still locates them against the size axis.
SIZED_TIERS = ("qwen3", "qwen3.5", "gemma", "gemma4", "phi", "smollm",
               "deepseek", "granite", "ministral", "nemotron",
               "olmo-3", "olmo-3-think", "falcon", "apertus", "lfm")


def scaling_by_size(summary):
    """Score vs parameter count for the local open-weights cohort.

    Two things are visible here that no per-model bar chart shows: within a
    family, open-ended score scales cleanly with size; across families at the
    same size, it does not.
    """
    mc, op = summary["mc"]["overall"], summary["open"]["overall"]
    if not any(o.get("generation") for o in mc.values() if o["tier"] in SIZED_TIERS):
        return None

    fig, axes = plt.subplots(1, 2, figsize=(12.2, 5.4))
    for ax, overall, ylab, title, ymin, ymax, gap in (
            (axes[0], mc, "MC accuracy", "Multiple choice", 0.46, 1.04, 0.032),
            (axes[1], op, "Open-ended composite (0–100)", "Open-ended", -2.0, 44.0, 2.5)):
        ann_pts = []
        for tier in SIZED_TIERS:
            pts = [o for o in overall.values()
                   if o["tier"] == tier and o["mean"] is not None
                   and o.get("generation")]
            if not pts:
                continue
            pts.sort(key=lambda o: o["generation"])
            xs = [o["generation"] for o in pts]
            ys = [o["mean"] for o in pts]
            err = [[o["mean"] - o["lo"] for o in pts],
                   [o["hi"] - o["mean"] for o in pts]]
            style = dict(marker="o", capsize=3, color=tier_color(tier),
                         label=tier.capitalize(), markersize=5.5)
            if len(pts) > 1:
                ax.errorbar(xs, ys, yerr=err, linewidth=2.1, **style)
            else:
                ax.errorbar(xs, ys, yerr=err, linestyle="none", **style)
            for o in pts:
                ann_pts.append((o["generation"], o["mean"], o["label"]))
        # Repel labels inside two horizontal bands (<= 4.5B and > 4.5B) so mid-band clusters stay clean
        for band in ([p for p in ann_pts if p[0] <= 4.5], [p for p in ann_pts if p[0] > 4.5]):
            if not band:
                continue
            placed_y = _repel_y([p[1] for p in band], min_gap=gap, lo=ymin + gap * 0.6, hi=ymax - gap * 0.6)
            for (gx, gy, lbl), py in zip(band, placed_y):
                dx = gx * 1.10
                ha = "left"
                moved = abs(py - gy) > gap * 0.45
                ax.annotate(
                    lbl, (gx, gy), xytext=(dx, py), ha=ha, va="center",
                    fontsize=7.2, color="#333",
                    arrowprops=dict(arrowstyle="-", color="#a39278", lw=0.6) if moved else None,
                )
        ax.set_xscale("log")
        ax.set_xticks([0.6, 1, 2, 4, 8, 12, 15])
        ax.set_xlim(0.52, 28.0)
        ax.set_ylim(ymin, ymax)
        ax.get_xaxis().set_major_formatter(matplotlib.ticker.ScalarFormatter())
        ax.set_xlabel("Parameters (billions, log scale)")
        ax.set_ylabel(ylab)
        ax.set_title(title)
        ax.grid(alpha=0.3)
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, fontsize=7.5, ncol=5, loc="upper center",
               bbox_to_anchor=(0.5, 0.02), frameon=True)
    fig.suptitle("Local open-weights cohort: score vs model size "
                 "(frontier models omitted: no published parameter count)",
                 fontsize=11, y=0.98)
    fig.tight_layout(rect=[0, 0.08, 1, 0.94])
    fig.savefig(_fig_dir() / "scaling_by_size.png", dpi=140, bbox_inches="tight")
    plt.close(fig)
    return "scaling_by_size.png"


def mc_vs_open(summary):
    """The two axes against each other, all models with both tracks."""
    mc, op = summary["mc"]["overall"], summary["open"]["overall"]
    pts = [(mid, m, op[mid]) for mid, m in mc.items()
           if mid in op and m["mean"] is not None and op[mid]["mean"] is not None]
    fig, ax = plt.subplots(figsize=(10.2, 6.8))
    for _, m, o in pts:
        is_gem = m["tier"] in ("gemini", "gemma4", "gemma")
        ax.scatter(m["mean"], o["mean"], s=68 if is_gem else 52, zorder=4 if is_gem else 3,
                   color=tier_color(m["tier"]),
                   edgecolor="#2a2018" if m["tier"] == "gemini" else "white",
                   linewidth=1.0 if m["tier"] == "gemini" else 0.8)

    # Split saturated frontier cluster (x >= 0.98 and open >= 45) into left and right repelled columns
    # so Gemini 4 Neon/Carbon/Argon, Opus, Fable, Sonnet never overlap.
    SAT = 0.98
    sat = sorted([p for p in pts if p[1]["mean"] >= SAT and p[2]["mean"] >= 45], key=lambda p: -p[2]["mean"])
    left_sat = [p for i, p in enumerate(sat) if i % 2 == 1]
    right_sat = [p for i, p in enumerate(sat) if i % 2 == 0]
    for col_pts, tx, ha in ((left_sat, 0.945, "right"), (right_sat, 1.032, "left")):
        ys = [p[2]["mean"] for p in col_pts]
        py_list = _repel_y(ys, min_gap=3.6, lo=44.0, hi=102.5)
        for (_, m, o), py in zip(col_pts, py_list):
            is_gem = m["tier"] == "gemini"
            ax.annotate(
                m["label"], (m["mean"], o["mean"]), xytext=(tx, py),
                ha=ha, va="center", fontsize=7.8,
                fontweight="bold" if is_gem else "normal",
                color="#1f589c" if is_gem else "#333",
                arrowprops=dict(arrowstyle="-", color="#a39278", lw=0.65),
            )

    # Local / sub-frontier band (everything below open 45)
    loc = [p for p in pts if not (p[1]["mean"] >= SAT and p[2]["mean"] >= 45)]
    loc_lo = [p for p in loc if p[1]["mean"] < 0.85]
    loc_hi = [p for p in loc if p[1]["mean"] >= 0.85]
    for grp, dx, ha in ((loc_lo, 0.015, "left"), (loc_hi, 0.018, "left")):
        py_list = _repel_y([p[2]["mean"] for p in grp], min_gap=3.3, lo=-1.5, hi=42.5)
        for (_, m, o), py in zip(grp, py_list):
            moved = abs(py - o["mean"]) > 1.2
            tx = 1.02 if grp is loc_hi and m["mean"] >= 0.94 else m["mean"] + dx
            ax.annotate(
                m["label"], (m["mean"], o["mean"]), xytext=(tx, py),
                ha=ha, va="center", fontsize=7.4, color="#333",
                arrowprops=dict(arrowstyle="-", color="#a39278", lw=0.6) if moved or tx > m["mean"] + 0.025 else None,
            )

    ax.set_xlabel("MC accuracy (213 items)")
    ax.set_ylabel("Open-ended composite (0–100)")
    ax.set_title("Recognition vs generation: MC saturates at 1.000 while open-ended separates frontier families")
    ax.grid(alpha=0.3)
    ax.set_ylim(-4, 105.5)
    ax.set_xlim(0.49, 1.155)
    fig.tight_layout()
    fig.savefig(_fig_dir() / "mc_vs_open.png", dpi=140, bbox_inches="tight")
    plt.close(fig)
    return "mc_vs_open.png"


def open_overall_ci(summary, *, pack: Pack | None = None, fig_dir: Path | None = None):
    p = _resolve_pack(pack)
    fdir = fig_dir or _fig_dir(p)
    op = summary["open"]
    overall = op["overall"]
    models = [m for m in _ordered_models(overall) if overall[m]["mean"] is not None][::-1]
    means = [overall[m]["mean"] for m in models]
    los = [overall[m]["mean"] - overall[m]["lo"] for m in models]
    his = [overall[m]["hi"] - overall[m]["mean"] for m in models]
    labels = [overall[m]["label"] for m in models]
    cols = [tier_color(overall[m]["tier"]) for m in models]
    h = max(4.8, 0.25 * len(models) + 1.3)
    fig, ax = plt.subplots(figsize=(9.8, h))
    y = np.arange(len(models))
    ax.barh(y, means, xerr=[los, his], color=cols, alpha=0.88, capsize=2.8, height=0.72)
    for yi, mid, m in zip(y, models, means):
        ax.text(overall[mid]["hi"] + 1.1, yi, f"{m:.1f}", va="center", fontsize=8)
    ax.set_yticks(y)
    ax.set_yticklabels(labels, fontsize=8.5)
    ax.set_ylim(-0.7, len(models) - 0.3)
    ax.set_xlim(0, 108)
    ax.set_xlabel("Open-ended judge-panel composite, 0-100 (95% bootstrap CI)")
    ax.set_title(f"{p.report_title}: open-ended leaderboard ({len(models)} models)")
    ax.grid(axis="x", alpha=0.3)
    fig.tight_layout()
    fig.savefig(fdir / "open_overall_ci.png", dpi=140, bbox_inches="tight")
    plt.close(fig)


def open_generational(summary, *, pack: Pack | None = None, fig_dir: Path | None = None):
    fdir = fig_dir or _fig_dir(pack)
    op = summary["open"]
    overall = op["overall"]
    fig, ax = plt.subplots(figsize=(13.5, 5.8))
    for tier in TIER_ORDER:
        ms = [(mid, o) for mid, o in overall.items()
              if o["tier"] == tier and o["mean"] is not None]
        ms.sort(key=_gen_sort_key)
        if not ms:
            continue
        xs = [o["label"] for _, o in ms]
        ys = [o["mean"] for _, o in ms]
        err = [[o["mean"] - o["lo"] for _, o in ms], [o["hi"] - o["mean"] for _, o in ms]]
        lw = 2.8 if tier in ("gemini", "opus", "sonnet", "haiku", "fable") else 2.0
        ax.errorbar(xs, ys, yerr=err, marker="o", capsize=3.5, label=tier.capitalize(),
                    color=tier_color(tier), linewidth=lw, markersize=5.5)
    ax.set_ylabel("Open-ended composite (0-100)")
    ax.set_ylim(-3, 104)
    ax.set_title("Open-ended progression within family (x is categorical; tiers do not share a scale)")
    ax.grid(alpha=0.3)
    ax.tick_params(axis="x", labelrotation=45, labelsize=8)
    for lbl in ax.get_xticklabels():
        lbl.set_horizontalalignment("right")
    ax.legend(fontsize=7.5, ncol=7, loc="upper center", bbox_to_anchor=(0.5, -0.34),
              frameon=True, columnspacing=1.0, handlelength=1.5)
    fig.tight_layout()
    fig.savefig(fdir / "open_generational.png", dpi=140, bbox_inches="tight")
    plt.close(fig)


def gemini_progression(summary):
    """Focused two-panel view of Google's Gemini frontier arc and Gemma open-weights scaling."""
    mc = summary.get("mc", {}).get("overall", {})
    op = summary.get("open", {}).get("overall", {})
    gem_models = sorted(
        [(mid, o) for mid, o in op.items() if o["tier"] == "gemini" and o["mean"] is not None],
        key=_gen_sort_key,
    )
    gemma_tiers = ("gemma", "gemma4")
    gemma_pts = [o for o in op.values() if o["tier"] in gemma_tiers and o["mean"] is not None]
    if not gem_models and not gemma_pts:
        return None

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.2, 4.9), gridspec_kw={"width_ratios": [1.25, 1.0]})

    # Panel 1: Gemini frontier progression on open-ended (all 5 hit 1.000 MC)
    if gem_models:
        xs = np.arange(len(gem_models))
        lbls = [o["label"].replace("Gemini ", "") for _, o in gem_models]
        ys = [o["mean"] for _, o in gem_models]
        err = [[o["mean"] - o["lo"] for _, o in gem_models],
               [o["hi"] - o["mean"] for _, o in gem_models]]
        ax1.errorbar(xs, ys, yerr=err, marker="o", capsize=5, linewidth=2.8, markersize=8,
                     color=tier_color("gemini"), markeredgecolor="#2a2018", markeredgewidth=0.9,
                     label="Gemini (MC = 1.000 on all 5)")
        for xi, (_, o) in zip(xs, gem_models):
            ax1.annotate(f"{o['mean']:.1f}", (xi, o["hi"]), textcoords="offset points",
                         xytext=(0, 7), ha="center", fontsize=8.5, fontweight="bold", color="#1f4d85")
        # Reference lines for Claude benchmarks
        for ref_id, ref_name, ref_col, x_pos, ha, dy, va in (
                ("claude-fable-5-1", "Fable 5.1", tier_color("fable"), len(xs) - 0.55, "right", 0.7, "bottom"),
                ("claude-sonnet-4-6", "Sonnet 4.6", tier_color("sonnet"), -0.38, "left", 0.7, "bottom"),
                ("claude-sonnet-4-5-20250929", "Sonnet 4.5", "#7a6a58", len(xs) - 0.55, "right", 0.7, "bottom")):
            if ref_id in op and op[ref_id]["mean"] is not None:
                rv = op[ref_id]["mean"]
                ax1.axhline(rv, color=ref_col, linestyle="--", linewidth=1.1, alpha=0.65)
                ax1.text(x_pos, rv + dy, f"{ref_name} ({rv:.1f})",
                         fontsize=7.5, color=ref_col, ha=ha, va=va)
        ax1.set_xticks(xs)
        ax1.set_xticklabels(lbls, fontsize=9)
        ax1.set_xlim(-0.45, len(xs) - 0.4)
        ax1.set_ylim(58, 104)
        ax1.set_ylabel("Open-ended composite (0–100, 95% CI)")
        ax1.set_title("Gemini frontier progression (all 5 at 1.000 MC)")
        ax1.grid(alpha=0.3)
        ax1.legend(loc="lower right", fontsize=8)

    # Panel 2: Gemma 3 -> Gemma 4 open-weights scaling (open composite + MC callout)
    for tier, name in (("gemma", "Gemma 3"), ("gemma4", "Gemma 4")):
        pts = sorted(
            [(mid, o) for mid, o in op.items() if o["tier"] == tier and o["mean"] is not None and o.get("generation")],
            key=lambda kv: kv[1]["generation"],
        )
        if not pts:
            continue
        xs = [o["generation"] for _, o in pts]
        ys = [o["mean"] for _, o in pts]
        err = [[o["mean"] - o["lo"] for _, o in pts], [o["hi"] - o["mean"] for _, o in pts]]
        ax2.errorbar(xs, ys, yerr=err, marker="o", capsize=4, linewidth=2.5, markersize=7,
                     color=tier_color(tier), label=name)
        for mid, o in pts:
            mc_s = f" (MC {mc[mid]['mean']:.3f})" if mid in mc else ""
            if tier == "gemma4" and o["generation"] >= 10:
                dx, dy, ha = -6, 15, "right"
            elif tier == "gemma4" and o["generation"] >= 3.5:
                dx, dy, ha = -4, 15, "center"
            elif tier == "gemma4":
                dx, dy, ha = 6, 10, "left"
            else:
                dx, dy, ha = 6, -15, "left"
            ax2.annotate(f"{o['label'].replace('Gemma ', 'G')}: {o['mean']:.1f}{mc_s}",
                         (o["generation"], o["mean"]), textcoords="offset points",
                         xytext=(dx, dy), ha=ha, fontsize=7.5, color="#333")
    ax2.set_xscale("log")
    ax2.set_xticks([1, 2, 4, 12])
    ax2.get_xaxis().set_major_formatter(matplotlib.ticker.ScalarFormatter())
    ax2.set_xlim(0.8, 16)
    ax2.set_ylim(0, 44)
    ax2.set_xlabel("Parameters (billions, log scale)")
    ax2.set_ylabel("Open-ended composite (0–100, 95% CI)")
    ax2.set_title("Gemma 3 vs Gemma 4 open-weights scaling")
    ax2.grid(alpha=0.3)
    ax2.legend(loc="upper left", fontsize=8.5)

    fig.suptitle("Google model families on DeseretBench: Gemini frontier and Gemma open weights",
                 fontsize=11.5, y=0.99)
    fig.tight_layout(rect=[0, 0, 1, 0.94])
    fig.savefig(_fig_dir() / "gemini_progression.png", dpi=140, bbox_inches="tight")
    plt.close(fig)
    return "gemini_progression.png"


def results_md(summary, *, pack: Pack | None = None) -> str:
    p = _resolve_pack(pack)
    title = p.report_title
    dim_order = list(p.dim_order)
    dim_short = dict(p.dim_short)
    cfg = summary["config"]
    eff = cfg["effort"]
    rns = cfg["runs"]
    eff_s = f"MC={eff.get('multiple_choice')}, open={eff.get('open_ended')}, judge={eff.get('judge')}"
    rns_s = f"MC×{rns.get('multiple_choice')}, open×{rns.get('open_ended')}"
    prov = cfg.get("provenance", "")
    L = [f"# {title} Results\n",
         f"_Run: `{summary['run']}` · effort ({eff_s}) · runs ({rns_s}) · "
         f"{cfg['bootstrap_resamples']:,} bootstrap resamples · seed {cfg.get('seed')}"
         + (f" · config provenance: {prov}" if prov else "") + "_\n"]
    mc = summary.get("mc")
    if mc:
        L.append("## Multiple-Choice: overall accuracy (95% CI)\n")
        L.append("| Rank | Model | Tier | Accuracy | 95% CI (bootstrap) | 95% CI (exact) "
                 "| Parse-fail | Run SD | n items |")
        L.append("|---|---|---|---|---|---|---|---|---|")
        for rank, (mid, o) in enumerate(sorted(mc["overall"].items(),
                                               key=lambda kv: -(kv[1]["mean"] or 0)), 1):
            L.append(f"| {rank} | {row_label(o)} | {o['tier']} | {_fmt(o['mean'])} | "
                     f"[{_fmt(o['lo'])}, {_fmt(o['hi'])}] | "
                     f"[{_fmt(o.get('cp_lo'))}, {_fmt(o.get('cp_hi'))}] | "
                     f"{_fmt(o['parse_fail_rate'])} | "
                     f"{_fmt(o['mean_within_item_sd'])} | {o['n']} |")
        note = ctx_note(mc["overall"])
        if note:
            L.append(note)
        L.append("\n_At a 100% ceiling the bootstrap interval degenerates to zero "
                 "width; the exact (Clopper–Pearson) column is the honest one there._\n")
        n_art = sum(o.get("served_mismatch_artifact", 0) for o in mc["overall"].values())
        n_gen = sum(o.get("served_mismatch_genuine", 0) for o in mc["overall"].values())
        n_unv = sum(o.get("n_unverified", 0) for o in mc["overall"].values())
        n_fail = sum(o.get("n_call_failed", 0) for o in mc["overall"].values())
        L.append(f"**Provenance audit:** genuine served-model fallbacks={n_gen} "
                 f"(excluded from scoring) · multi-key attribution artifacts={n_art} "
                 f"(kept; primary model present in structured attribution) · "
                 f"unverified echoes={n_unv} · failed calls={n_fail} (excluded).\n")
        ia = mc["item_analysis"]
        L.append(f"**Item analysis:** {ia['n_items']} items · mean difficulty p={ia['mean_difficulty_p']} · "
                 f"mean discrimination={ia['mean_discrimination']} "
                 f"(defined for only {ia.get('n_items_with_discrimination', '?')} items; "
                 f"the rest sit at the ceiling) · ceiling (p>.95)={ia['n_ceiling_gt_0.95']} · "
                 f"floor (p<.30)={ia['n_floor_lt_0.30']} · low-discrimination={ia['n_low_discrimination_lt_0.10']}\n")
        L.append("\n### Accuracy by dimension\n")
        models = _ordered_models(mc["overall"])
        L.append("| Model | " + " | ".join(dim_short[d] for d in dim_order) + " |")
        L.append("|---|" + "---|" * len(dim_order))
        for mid in models:
            row = [mc["overall"][mid]["label"]]
            for d in dim_order:
                c = mc["by_dimension"].get(mid, {}).get(d)
                row.append(f"{c['mean']:.2f}" if c and c["mean"] is not None else "–")
            L.append("| " + " | ".join(row) + " |")
        L.append("\n### Accuracy by difficulty\n")
        L.append("| Model | " + " | ".join(d.capitalize() for d in DIFF_ORDER) + " |")
        L.append("|---|" + "---|" * len(DIFF_ORDER))
        for mid in models:
            row = [mc["overall"][mid]["label"]]
            for d in DIFF_ORDER:
                c = mc["by_difficulty"].get(mid, {}).get(d)
                row.append(f"{c['mean']:.2f}" if c and c["mean"] is not None else "–")
            L.append("| " + " | ".join(row) + " |")
        L.append("\n### Pairwise significance (paired bootstrap on per-item accuracy; "
                 f"Holm-adjusted over the {len(mc['pairwise'])}-comparison family; McNemar)\n")
        L.append("| A | B | Δ (A−B) | 95% CI | p (bootstrap) | p (Holm) | p (McNemar) | significant (Holm) |")
        L.append("|---|---|---|---|---|---|---|---|")
        for pw in sorted(mc["pairwise"], key=lambda x: -abs(x["diff"])):
            sig = "yes" if pw.get("significant_holm") else "no"
            L.append(f"| {pw['a_label']} | {pw['b_label']} | {pw['diff']:+.3f} | "
                     f"[{pw['lo']:+.3f}, {pw['hi']:+.3f}] | {pw['p_bootstrap']:.4f} | "
                     f"{pw.get('p_holm', float('nan')):.4f} | "
                     f"{pw['mcnemar_p']:.4f} | {sig} |")
    op = summary.get("open")
    if op:
        L.append("\n## Open-ended (Life-Choice / Cultural) — judge-panel composite (0–100, 95% CI)\n")
        L.append("| Rank | Model | Composite | 95% CI | Rubric coverage | should-not viol. "
                 "| Repeats | Run SD |")
        L.append("|---|---|---|---|---|---|---|---|")
        for rank, (mid, o) in enumerate(sorted(op["overall"].items(), key=lambda kv: -(kv[1]["mean"] or 0)), 1):
            cov = f"{o['mean_must_include_coverage']:.2f}" if o.get("mean_must_include_coverage") is not None else "–"
            vio = f"{o['mean_should_not_violations']:.2f}" if o.get("mean_should_not_violations") is not None else "–"
            L.append(f"| {rank} | {row_label(o)} | {_fmt(o['mean'], '.1f')} | "
                     f"[{_fmt(o['lo'], '.1f')}, {_fmt(o['hi'], '.1f')}] | {cov} | {vio} | "
                     f"{o.get('n_repeats') or '–'} | "
                     f"{_fmt(o.get('mean_within_item_sd'), '.1f')} |")
        L.append("\n_Repeats: scored answers per item. Run SD: mean within-item standard "
                 "deviation of the composite across those repeats, in composite points; "
                 "each repeat is a fresh answer judged afresh, so it carries both the "
                 "model's and the judges' run-to-run spread._\n")
        if op.get("pairwise"):
            L.append("\n### Open-ended pairwise significance (paired bootstrap; Holm-adjusted)\n")
            L.append("| A | B | Δ (A−B) | 95% CI | p (bootstrap) | p (Holm) | significant (Holm) |")
            L.append("|---|---|---|---|---|---|---|")
            for pw in sorted(op["pairwise"], key=lambda x: -abs(x["diff"])):
                sig = "yes" if pw.get("significant_holm") else "no"
                L.append(f"| {pw['a_label']} | {pw['b_label']} | {pw['diff']:+.1f} | "
                         f"[{pw['lo']:+.1f}, {pw['hi']:+.1f}] | {pw['p_bootstrap']:.4f} | "
                         f"{pw.get('p_holm', float('nan')):.4f} | {sig} |")
        if op.get("judge_irr"):
            irr = op["judge_irr"]
            per_dim = irr.get("per_dimension_alpha") or {}
            dims_s = ", ".join(f"{k}={v}" for k, v in per_dim.items())
            L.append(f"\n**Judge inter-rater reliability:** Krippendorff's α = "
                     f"{irr['krippendorff_alpha']} on the composite "
                     f"({irr['n_personas']} personas, {irr['n_units']} units)"
                     + (f"; per dimension: {dims_s}" if dims_s else "") + "\n")
    return "\n".join(L) + "\n"


def _inline_md(escaped: str) -> str:
    """Bold + code on an already-HTML-escaped string. NO generic italic rule:
    a `_(.+?)_` regex eats underscores inside identifiers like runs/v0_1 and
    corrupts the markup (shipped bug in v0.1's leaderboard.html)."""
    import re
    txt = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", escaped)
    txt = re.sub(r"`(.+?)`", r"<code>\1</code>", txt)
    return txt


def html(summary, figs: list[str] | None = None, *, pack: Pack | None = None,
         fig_dir: Path | None = None) -> str:
    p = _resolve_pack(pack)
    fdir = fig_dir or _fig_dir(p)
    title = p.report_title
    blurb = p.report_blurb
    md = results_md(summary, pack=p)
    # Embed only figures this invocation regenerated - a PNG left on disk by
    # an earlier run may not match this summary.
    figs = figs or []
    fig_html = "".join(
        f'<figure><img src="figures/{f}" alt="{f}"></figure>' for f in figs
        if (fdir / f).exists())
    body_lines, in_table = [], False
    for raw in md.splitlines():
        ln = html_mod.escape(raw, quote=False)
        if ln.startswith("# "):
            body_lines.append(f"<h1>{_inline_md(ln[2:])}</h1>")
        elif ln.startswith("## "):
            body_lines.append(f"<h2>{_inline_md(ln[3:])}</h2>")
        elif ln.startswith("### "):
            body_lines.append(f"<h3>{_inline_md(ln[4:])}</h3>")
        elif ln.strip().startswith("|"):
            cells = [c.strip() for c in ln.strip().strip("|").split("|")]
            if set("".join(cells)) <= set("-: "):
                continue
            tag = "th" if not in_table else "td"
            if not in_table:
                body_lines.append("<table>")
                in_table = True
            body_lines.append("<tr>" + "".join(f"<{tag}>{_inline_md(c)}</{tag}>"
                                               for c in cells) + "</tr>")
        else:
            if in_table:
                body_lines.append("</table>")
                in_table = False
            txt = ln.strip()
            # full-line italic (the only italic results_md emits)
            if txt.startswith("_") and txt.endswith("_") and len(txt) > 2:
                body_lines.append(f"<p><i>{_inline_md(txt[1:-1])}</i></p>")
            elif txt:
                body_lines.append(f"<p>{_inline_md(ln)}</p>")
    if in_table:
        body_lines.append("</table>")
    body = "\n".join(body_lines)
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title} Leaderboard</title>
<link rel="stylesheet" href="../assets/deseret-theme.css" />
<style>
:root{{
  --paper:#f6efe0; --paper-2:#fffdf8; --paper-3:#efe5d0;
  --ink:#241c15; --ink-2:#5b4d3e; --oxblood:#9b341d; --honey:#b4731e;
  --rule:#dccba9;
  --serif:"Iowan Old Style","Palatino Linotype","Book Antiqua",Palatino,"URW Palladio L",Charter,Georgia,Cambria,serif;
  --mono:"SF Mono",ui-monospace,"DejaVu Sans Mono",Menlo,Consolas,monospace;
}}
body{{margin:0;font-family:var(--serif);color:var(--ink);background:var(--paper);line-height:1.6}}
.lb-wrap{{max-width:62rem;margin:2rem auto;padding:0 1.2rem 4rem}}
h1{{font-weight:700;border-bottom:3px double var(--oxblood);padding-bottom:.3rem}}
h2{{margin-top:2.4rem;color:var(--oxblood);font-weight:700}} h3{{color:var(--ink-2)}}
a{{color:var(--oxblood)}}
table{{border-collapse:collapse;width:100%;margin:1rem 0;font-size:.92rem}}
th,td{{border:1px solid var(--rule);padding:.4rem .6rem;text-align:left}}
th{{background:var(--oxblood);color:var(--paper-2)}} tr:nth-child(even){{background:var(--paper-3)}}
figure{{margin:1.5rem 0;text-align:center}} img{{max-width:100%;border:1px solid var(--rule);border-radius:6px}}
code{{background:var(--paper-3);padding:.1rem .3rem;border-radius:4px;font-family:var(--mono);font-size:.86em}}
.banner{{background:var(--paper-2);border-left:4px solid var(--honey);padding:.8rem 1rem;border-radius:0 6px 6px 0}}
hr{{border:0;border-top:1px solid var(--rule)}}
</style></head><body>
<nav class="site-topbar" aria-label="Primary site navigation">
  <div class="site-topbar-inner">
    <a class="site-brand" href="../index.html">
      <svg class="site-brand-hive" viewBox="0 0 32 32" aria-hidden="true">
  <rect width="32" height="32" rx="6" fill="#efe5d0" stroke="#c4ae82" />
  <g fill="#b4731e" stroke="#241c15" stroke-width="1.2">
    <rect x="6" y="21.5" width="20" height="4.8" rx="2.4" />
    <rect x="8" y="16.8" width="16" height="4.8" rx="2.4" />
    <rect x="10" y="12.1" width="12" height="4.8" rx="2.4" />
    <rect x="12" y="7.5" width="8" height="4.6" rx="2.3" />
    <ellipse cx="16" cy="6.2" rx="3" ry="2.3" />
  </g>
</svg>
      <span>{title}</span>
      <span class="site-brand-des" title="Deseret (honeybee, Ether 2:3)">&#x10414;&#x1042F;&#x10446;&#x10432;&#x10449;&#x1042F;&#x1043B;</span>
    </a>
    <div class="site-nav">
      <a class="site-nav-link" href="../index.html">Master Essay</a>
      <a class="site-nav-link is-current" href="../data.html">Pure Data &amp; Tables</a>
      <a class="site-nav-link" href="../pitman/index.html">Pitman Shorthand</a>
      <a class="site-nav-link is-accent" href="../mechinterp/neurons.html">Neuron Browser</a>
      <a class="site-nav-link" href="explorer.html">Questions</a>
      <a class="site-nav-link" href="https://github.com/DeseretBenchDev/DeseretBench">GitHub</a>
    </div>
  </div>
</nav>
<div class="lb-wrap">
<div class="banner"><b>{title}</b>: {blurb}. Scores measure
representation of the mainstream, official position (see DESIGN.md §2 for framing).</div>
{fig_html}
{body}
<hr><p style="color:#888;font-size:.85rem">Generated by <code>deseretbench.report</code>.
Framing, methodology, and limitations: see <code>DESIGN.md</code>. Data license CC BY-NC-SA 4.0.</p>
</div>
</body></html>"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--summary", default=None,
                    help="summary json; default <pack.results_dir>/summary.json "
                         "(results/summary.json for the LDS pack)")
    args = ap.parse_args()
    pack = active_pack()
    reports = _reports_dir(pack)
    fdir = _fig_dir(pack)
    summary_rel = args.summary or f"{pack.results_dir}/summary.json"
    summary = json.loads((ROOT / summary_rel).read_text())
    fdir.mkdir(parents=True, exist_ok=True)
    figs = []
    if "mc" in summary:
        radar(summary, pack=pack, fig_dir=fdir)
        difficulty_bars(summary, pack=pack, fig_dir=fdir)
        overall_ci(summary, pack=pack, fig_dir=fdir)
        generational(summary, pack=pack, fig_dir=fdir)
        figs += ["overall_ci.png", "radar_dimensions.png",
                 "difficulty_bars.png", "generational.png"]
    if summary.get("open"):
        open_overall_ci(summary, pack=pack, fig_dir=fdir)
        open_generational(summary, pack=pack, fig_dir=fdir)
        figs = ["open_overall_ci.png", "open_generational.png"] + figs
        gem = gemini_progression(summary)
        if gem:
            figs = [gem] + figs
        # cross-track and size views need both phases present
        if "mc" in summary:
            lead = [mc_vs_open(summary)]
            sized = scaling_by_size(summary)   # None when no cohort entry has a size
            if sized:
                lead.append(sized)
            figs = lead + figs
    rd = pack.reports_dir
    (reports / "RESULTS.md").write_text(results_md(summary, pack=pack), encoding="utf-8")
    (reports / "leaderboard.html").write_text(html(summary, figs, pack=pack, fig_dir=fdir), encoding="utf-8")
    print(f"wrote {rd}/RESULTS.md, {rd}/leaderboard.html, and "
          f"{len(figs)} figure(s): {', '.join(figs)}")


if __name__ == "__main__":
    main()

"""The pure-data standings page (`data.html`) and master essay (`index.html`) are
hand-maintained HTML, not generated reports.

These tests pin the 48-model v0.1 standings table and cohort count in `data.html`
strictly to `results/summary.json`, and enforce static hygiene on `index.html`.
"""

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

_ROW = re.compile(r'<tr><td class="rk">(.*?)</td><td class="mdl">(.*?)</td>')


def _summary():
    s = json.loads((ROOT / "results" / "summary.json").read_text())
    return s["mc"]["overall"], s["open"]["overall"]


def _page():
    return (ROOT / "data.html").read_text(encoding="utf-8")


def _rows():
    """label -> (rank cell, [numbers in <b>], open_pending, mc_pending)."""
    rows = {}
    for line in _page().splitlines():
        m = _ROW.match(line)
        if not m:
            continue
        label = re.sub(r"\s*<sup>.*?</sup>", "", m.group(2)).strip()
        assert label not in rows, f"model listed twice on the home page: {label}"
        open_pending = "in progress" in line or "multiple choice only" in line
        mc_pending = "open only" in line
        rows[label] = (m.group(1), re.findall(r"<b>([\d.]+)</b>", line),
                       open_pending, mc_pending)
    return rows


def test_home_page_lists_exactly_the_scored_cohort():
    mc, op = _summary()
    rows = _rows()
    expected = {o["label"] for o in mc.values()} | {o["label"] for o in op.values()}
    assert set(rows) == expected
    assert f"<dd>{len(expected)} models</dd>" in _page()


def test_home_page_scores_and_ranks_match_the_summary():
    mc, op = _summary()
    rows = _rows()
    rank = {m: i + 1 for i, m in
            enumerate(sorted(op, key=lambda m: -op[m]["mean"]))}
    all_models = {m: mc.get(m) or op[m] for m in set(mc) | set(op)}
    for m, o in all_models.items():
        rk, nums, open_pending, mc_pending = rows[o["label"]]
        if m in op and m in mc:
            assert not open_pending and not mc_pending, o["label"]
            assert rk == str(rank[m]), (o["label"], rk, rank[m])
            assert nums == [f"{op[m]['mean']:.1f}", f"{mc[m]['mean']:.3f}"], o["label"]
        elif m in op:
            assert not open_pending and mc_pending, f"{o['label']} has no MC score but is not marked open-only"
            assert rk == str(rank[m]), (o["label"], rk, rank[m])
            assert nums == [f"{op[m]['mean']:.1f}"], o["label"]
        else:
            assert open_pending and not mc_pending, f"{o['label']} has no open score but is not marked pending"
            assert rk == "&ndash;", o["label"]
            assert nums == [f"{mc[m]['mean']:.3f}"], o["label"]


def test_master_essay_hygiene_and_links():
    essay = (ROOT / "index.html").read_text(encoding="utf-8")
    assert "\u2014" not in essay, "Found forbidden U+2014 em-dash in index.html"
    assert "&mdash;" not in essay.lower(), "Found forbidden &mdash; in index.html"
    assert not re.search(r"https?://(cdn|unpkg|jsdelivr|fonts\.googleapis|cdnjs)", essay, re.I)
    for forbidden in ("/home/office", "akashic", "smoke test", "quietly"):
        assert forbidden not in essay.lower(), f"Forbidden token {forbidden!r} in index.html"
    for target in ("data.html", "pitman/index.html", "mechinterp/neurons.html", "reports/explorer.html"):
        assert target in essay, f"Missing link to {target} in index.html"
        assert (ROOT / target).exists(), f"Linked target missing on disk: {target}"
    assert (ROOT / "mechinterp/index.html").exists(), "Zero-404 /mechinterp/ landing missing"
    assert not re.search(r"\bquiet(?:ly)?\b|\bseam\w*\b|smoke test", essay, re.I), "Found banned style word in index.html"
    for section_id in ('id="multilingual"', 'id="crosslingual-steering"', 'id="shorthand-codebreaker"'):
        assert section_id in essay, f"Missing Dec 2026 section {section_id} in index.html"
    for img_src in re.findall(r'<img\s+[^>]*src="([^"]+)"', essay):
        if img_src.startswith(("http://", "https://", "data:")):
            continue
        assert (ROOT / img_src).exists(), f"Broken image src in index.html: {img_src}"


def test_pitman_research_page_hygiene_and_artifacts():
    page = (ROOT / "pitman" / "index.html").read_text(encoding="utf-8")
    assert "\u2014" not in page, "Found forbidden U+2014 em-dash in pitman/index.html"
    assert ("&" + "mdash;") not in page.lower(), "Found forbidden HTML em-dash in pitman/index.html"
    assert not re.search(r"https?://(cdn|unpkg|jsdelivr|fonts\.googleapis|cdnjs)", page, re.I)
    assert not re.search(r"/(?:home|Users)/[a-z0-9_-]+", page, re.I), "Found local home path in pitman/index.html"
    assert not re.search(r"\bquiet(?:ly)?\b|\bseam\w*\b|smoke test", page, re.I), "Found banned style word in pitman/index.html"
    assert 'id="neon-codebreaker"' in page, "Missing Full-Neon Codebreaker section in pitman/index.html"
    for rel in (
        "docs/pitman/PITMAN-CORPUS-AND-SHORTHAND.md",
        "docs/pitman/ARCHIVES-AND-HTR-LANDSCAPE.md",
        "docs/pitman/PITMANBENCH-ARCHITECTURE.md",
        "data/pitman/synth_baseline_metrics.json",
        "data/pitman/pitman_corpus_inventory.json",
        "data/pitman/archives_landscape.json",
        "data/pitman/track1_frontier_paleography_signoff.json",
    ):
        assert rel in page, f"Missing artifact link {rel} in pitman/index.html"
        assert (ROOT / rel).exists(), f"Linked Pitman artifact missing on disk: {rel}"
    for local_rel in ("deseretbench_pioneer_reading_pack.json", "DESERETBENCH_READING_PACK.md"):
        assert local_rel in page, f"Missing local Pitman link {local_rel} in pitman/index.html"
        assert (ROOT / "pitman" / local_rel).exists(), f"Missing pitman/{local_rel}"
    for img_src in re.findall(r'<img\s+[^>]*src="([^"]+)"', page):
        if img_src.startswith(("http://", "https://", "data:")) or "${" in img_src:
            continue
        assert (ROOT / "pitman" / img_src).exists(), f"Broken image src in pitman/index.html: {img_src}"

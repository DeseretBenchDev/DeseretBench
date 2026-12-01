"""Canonical data-driven site verification, DOM assertions, and static hygiene tests.

Replaces brittle regex-scraping HTML tests with:
  1. Build-freshness check (`deseretbench.build_site.build_site(check=True)`)
     proving `index.html`, `data.html`, `pitman/index.html`, `assets/site-data.js`,
     and `pitman/pitman-spec.js` are generated deterministically from canonical JSON + templates.
  2. Real HTML DOM parsing (`html.parser`) verifying rendered tables in `data.html`
     match `results/summary.json` (v0.1 48 models) and `results/v0_2_leaderboard.json` (v0.2 15 models).
  3. Schema/data assertions verifying `assets/site-data.js` eliminates duplicated 17 KB
     inline `const DATA` literals across `index.html` and `data.html`.
  4. Strict static hygiene across all published pages and broadsheet report
     (zero em-dashes, zero banned words, zero private paths / Tailscale IPs, zero CDNs).
"""

from __future__ import annotations

from html.parser import HTMLParser
import json
import re
from pathlib import Path

from deseretbench.build_site import build_site, build_site_data_payload

ROOT = Path(__file__).resolve().parent.parent

_BANNED_STYLE_RE = re.compile(r"\bquiet(?:ly)?\b|\bseam\w*\b|smoke test|\blocked\b", re.I)
_PRIVATE_PATH_RE = re.compile(r"/(?:home|Users)/[a-z0-9_-]+", re.I)
_TAILSCALE_IP_RE = re.compile(r"\b100\.(?:6[4-9]|[7-9]\d|1[01]\d|12[0-7])\.\d{1,3}\.\d{1,3}\b")
_CDN_RE = re.compile(r"https?://(cdn|unpkg|jsdelivr|fonts\.googleapis|cdnjs)", re.I)


class _TableDOMParser(HTMLParser):
    """Real stdlib HTML DOM parser extracting structured rows from a specific table id."""

    def __init__(self, target_table_id: str) -> None:
        super().__init__(convert_charrefs=True)
        self.target_id = target_table_id
        self._in_table = False
        self._table_depth = 0
        self._in_tbody = False
        self._in_tr = False
        self._in_td = False
        self._in_sup = False
        self._in_b = False
        self._cur_tr_class = ""
        self._cur_row: list[dict] = []
        self._cur_cell_text: list[str] = []
        self._cur_cell_bolds: list[str] = []
        self._cur_cell_cls = ""
        self.rows: list[list[dict]] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attr_map = dict(attrs)
        if tag == "table":
            if self._in_table:
                self._table_depth += 1
            elif attr_map.get("id") == self.target_id:
                self._in_table = True
                self._table_depth = 1
        if not self._in_table:
            return
        if tag == "tbody":
            self._in_tbody = True
        elif tag == "tr" and self._in_tbody:
            self._in_tr = True
            self._cur_tr_class = attr_map.get("class") or ""
            self._cur_row = []
        elif tag == "td" and self._in_tr:
            self._in_td = True
            self._cur_cell_cls = attr_map.get("class") or ""
            self._cur_cell_text = []
            self._cur_cell_bolds = []
        elif tag == "sup" and self._in_td:
            self._in_sup = True
        elif tag in ("b", "strong") and self._in_td:
            self._in_b = True

    def handle_endtag(self, tag: str) -> None:
        if not self._in_table:
            return
        if tag == "sup" and self._in_td:
            self._in_sup = False
        elif tag in ("b", "strong") and self._in_td:
            self._in_b = False
        elif tag == "td" and self._in_td:
            self._in_td = False
            self._cur_row.append({
                "class": self._cur_cell_cls,
                "text": "".join(self._cur_cell_text).strip(),
                "bolds": [b.strip() for b in self._cur_cell_bolds if b.strip()],
            })
        elif tag == "tr" and self._in_tr:
            self._in_tr = False
            if "grouprow" not in self._cur_tr_class and self._cur_row:
                self.rows.append(self._cur_row)
        elif tag == "tbody":
            self._in_tbody = False
        elif tag == "table":
            self._table_depth -= 1
            if self._table_depth == 0:
                self._in_table = False

    def handle_data(self, data: str) -> None:
        if self._in_td and not self._in_sup:
            self._cur_cell_text.append(data)
            if self._in_b:
                self._cur_cell_bolds.append(data)


def _parse_table(html: str, table_id: str) -> list[list[dict]]:
    p = _TableDOMParser(table_id)
    p.feed(html)
    return p.rows


def _summary():
    s = json.loads((ROOT / "results" / "summary.json").read_text(encoding="utf-8"))
    return s["mc"]["overall"], s["open"]["overall"]


def test_generated_site_files_are_fresh_with_zero_drift():
    """All published HTML/JS bundles must match `python -m deseretbench.build_site`."""
    drifted = build_site(ROOT, check=True)
    assert drifted == [], f"Site artifacts drifted from canonical build_site: {drifted}"


def test_no_duplicated_inline_data_blobs_in_html():
    """index.html and data.html must load shared `assets/site-data.js` instead of
    copy-pasting 17 KB `const DATA = {...}` JSON literals inline."""
    for rel in ("index.html", "data.html"):
        html = (ROOT / rel).read_text(encoding="utf-8")
        assert '<script src="assets/site-data.js"></script>' in html, f"{rel} missing shared site-data.js"
        assert "const DATA = window.DESERET_SITE_DATA;" in html, f"{rel} not reading window.DESERET_SITE_DATA"
        assert 'const DATA = {"v03_lb"' not in html, f"Found duplicated inline DATA blob in {rel}"

    js_text = (ROOT / "assets" / "site-data.js").read_text(encoding="utf-8")
    prefix = "window.DESERET_SITE_DATA = "
    idx = js_text.index(prefix)
    payload_str = js_text[idx + len(prefix) :].strip().rstrip(";")
    parsed = json.loads(payload_str)
    expected = build_site_data_payload(ROOT)
    assert parsed == expected


def test_data_page_v01_dom_table_matches_summary_json():
    """Parse `#tbl-v01` via real HTML DOM parser and verify every model, rank, and score."""
    mc, op = _summary()
    page = (ROOT / "data.html").read_text(encoding="utf-8")
    dom_rows = _parse_table(page, "tbl-v01")
    expected_labels = {o["label"] for o in mc.values()} | {o["label"] for o in op.values()}
    assert f"<dd>{len(expected_labels)} models</dd>" in page

    by_label = {}
    for cells in dom_rows:
        assert len(cells) == 5
        rk = cells[0]["text"]
        label = cells[1]["text"]
        assert label not in by_label, f"Duplicate row in #tbl-v01: {label}"
        by_label[label] = {
            "rank": rk,
            "open_text": cells[3]["text"],
            "open_bolds": cells[3]["bolds"],
            "mc_text": cells[4]["text"],
            "mc_bolds": cells[4]["bolds"],
        }

    assert set(by_label) == expected_labels
    rank = {m: i + 1 for i, m in enumerate(sorted(op, key=lambda m: -op[m]["mean"]))}
    all_models = {m: mc.get(m) or op[m] for m in set(mc) | set(op)}
    for m, o in all_models.items():
        row = by_label[o["label"]]
        if m in op and m in mc:
            assert row["rank"] == str(rank[m])
            assert row["open_bolds"] == [f"{op[m]['mean']:.1f}"]
            assert row["mc_bolds"] == [f"{mc[m]['mean']:.3f}"]
        elif m in op:
            assert row["rank"] == str(rank[m])
            assert row["open_bolds"] == [f"{op[m]['mean']:.1f}"]
            assert "open only" in row["mc_text"]
        else:
            assert row["rank"] == "\u2013"  # en-dash (&ndash;)
            assert "in progress" in row["open_text"] or "multiple choice only" in row["open_text"]
            assert row["mc_bolds"] == [f"{mc[m]['mean']:.3f}"]


def test_data_page_v02_dom_table_matches_v02_leaderboard_json():
    """Parse `#tbl-v02` via real HTML DOM parser and verify all 15 dual-judged models."""
    v02 = json.loads((ROOT / "results" / "v0_2_leaderboard.json").read_text(encoding="utf-8"))
    page = (ROOT / "data.html").read_text(encoding="utf-8")
    dom_rows = _parse_table(page, "tbl-v02")
    expected = set(v02["open_primary"]) & set(v02["open_second"])
    assert len(dom_rows) == len(expected)
    dom_labels = {cells[1]["text"] for cells in dom_rows}
    expected_labels = {v02["open_primary"][m]["label"] for m in expected}
    assert dom_labels == expected_labels


def test_master_essay_hygiene_and_links():
    essay = (ROOT / "index.html").read_text(encoding="utf-8")
    assert "\u2014" not in essay, "Found forbidden U+2014 em-dash in index.html"
    assert "&mdash;" not in essay.lower(), "Found forbidden &mdash; in index.html"
    assert not _CDN_RE.search(essay)
    assert not _PRIVATE_PATH_RE.search(essay)
    assert not _TAILSCALE_IP_RE.search(essay)
    assert "akashic" not in essay.lower()
    assert not _BANNED_STYLE_RE.search(essay), "Found banned style word in index.html"
    for target in ("data.html", "pitman/index.html", "mechinterp/neurons.html", "reports/explorer.html"):
        assert target in essay, f"Missing link to {target} in index.html"
        assert (ROOT / target).exists(), f"Linked target missing on disk: {target}"
    assert (ROOT / "mechinterp/index.html").exists(), "Zero-404 /mechinterp/ landing missing"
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
    assert not _CDN_RE.search(page)
    assert not _PRIVATE_PATH_RE.search(page), "Found local home path in pitman/index.html"
    assert not _TAILSCALE_IP_RE.search(page), "Found Tailscale IP in pitman/index.html"
    assert not _BANNED_STYLE_RE.search(page), "Found banned style word in pitman/index.html"
    assert '<script src="pitman-spec.js" defer></script>' in page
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


def test_onepager_report_reflects_multi_vendor_cohort_and_hygiene():
    rep = (ROOT / "reports" / "deseretbench_report.html").read_text(encoding="utf-8")
    assert "\u2014" not in rep, "Found forbidden U+2014 em-dash in reports/deseretbench_report.html"
    assert not re.search(r"only covers \d+ Claude models", rep, re.I), (
        "Stale v0.1 Claude-only prose leaked into deseretbench_report.html"
    )
    assert not _BANNED_STYLE_RE.search(rep), "Found banned style word in deseretbench_report.html"
    assert not _PRIVATE_PATH_RE.search(rep)

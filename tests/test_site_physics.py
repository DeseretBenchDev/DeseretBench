"""Zero-false-positive site physics & navigation parity tests for DeseretBench.

Following design-system testing best practices, this suite checks ONLY
objectively provable invariants (consistent navigation across all tabs, zero
horizontal document overflow, zero desktop table horizontal scrollbars, zero
broken eager images, and zero uncaught JS exceptions) rather than subjective
aesthetic heuristics.
"""

from __future__ import annotations

import http.server
import json
import os
import re
import shutil
import subprocess
import tempfile
import threading
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent

CANONICAL_NAV_LABELS = [
    "Master Essay",
    "Pure Data & Tables",
    "Pitman Shorthand",
    "Neuron Browser",
    "Questions",
    "GitHub",
]

ALL_SITE_PAGES = [
    "index.html",
    "data.html",
    "pitman/index.html",
    "mechinterp/neurons.html",
    "reports/explorer.html",
    "mechinterp/index.html",
    "reports/leaderboard.html",
]


def _extract_nav_labels(html: str) -> list[str]:
    m = re.search(r'<div class="site-nav">(.*?)</div>', html, re.S)
    assert m, "Missing <div class=\"site-nav\"> block"
    links = re.findall(r"<a\b[^>]*>(.*?)</a>", m.group(1), re.S)
    cleaned = []
    for text in links:
        t = re.sub(r"<[^>]+>", "", text)
        t = t.replace("&amp;", "&")
        t = re.sub(r"\s+", " ", t).strip()
        cleaned.append(t)
    return cleaned


@pytest.mark.parametrize("rel_path", ALL_SITE_PAGES)
def test_canonical_six_link_topbar_nav(rel_path: str) -> None:
    html = (ROOT / rel_path).read_text(encoding="utf-8")
    assert _extract_nav_labels(html) == CANONICAL_NAV_LABELS, (
        f"{rel_path} topbar nav drifted from canonical 6 links"
    )


def _find_chromium() -> str | None:
    for name in ("chromium", "chromium-browser", "google-chrome"):
        found = shutil.which(name)
        if found:
            return found
    return None


@pytest.mark.skipif(_find_chromium() is None, reason="Headless Chromium not installed")
def test_desktop_zero_overflow_and_table_fit() -> None:
    """Verify zero horizontal document overflow and zero desktop table overflow."""
    chromium = _find_chromium()
    assert chromium is not None

    probe_js = (
        "<script>"
        "window.__dbErrs=[];"
        "window.addEventListener('error',e=>window.__dbErrs.push(e.message||'error'));"
        "window.addEventListener('load',()=>setTimeout(()=>{"
        "const docOv=document.documentElement.scrollWidth>window.innerWidth+1;"
        "const tbls=[...document.querySelectorAll('.mw-tbl-wrap,.tablewrap')].map((w,i)=>({"
        "i,cw:w.clientWidth,sw:w.scrollWidth,ov:w.scrollWidth>w.clientWidth+1}));"
        "const brokenImgs=[...document.querySelectorAll('img[src]')]"
        ".filter(im=>im.getAttribute('src')&&im.loading!=='lazy'&&im.complete&&im.naturalWidth===0)"
        ".map(im=>im.getAttribute('src'));"
        "const hasSiteData=!!window.DESERET_SITE_DATA;"
        "const v03Rows=document.querySelectorAll('#v03-lb-tbody tr,#v03-bulk-tbody tr').length;"
        "const v01Rows=document.querySelectorAll('#tbl-v01 tbody tr:not(.grouprow)').length;"
        "const pe=window.PITMAN_ENGINE;"
        "const pitmanOk=pe?{rDownDx:pe.STROKE_INVENTORY.R_DOWN.dx,rDownDy:pe.STROKE_INVENTORY.R_DOWN.dy,hasTreasure:!!pe.LEXICON.treasure,lexCount:Object.keys(pe.LEXICON).length}:null;"
        "document.title='__DB_PROBE__'+JSON.stringify({docOv,tbls,brokenImgs,hasSiteData,v03Rows,v01Rows,pitmanOk,errs:window.__dbErrs});"
        "},250));"
        "</script>"
    )

    class ProbeHandler(http.server.SimpleHTTPRequestHandler):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, directory=str(ROOT), **kwargs)

        def log_message(self, *args):
            pass

        def do_GET(self):
            clean_path = self.path.split("?", 1)[0]
            if clean_path in ("/index.html", "/data.html", "/pitman/index.html", "/mechinterp/neurons.html", "/reports/explorer.html"):
                fpath = ROOT / clean_path.lstrip("/")
                html = fpath.read_text(encoding="utf-8")
                injected = html.replace("</head>", probe_js + "</head>", 1).encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(injected)))
                self.end_headers()
                self.wfile.write(injected)
                return
            super().do_GET()

    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), ProbeHandler)
    port = srv.server_address[1]
    thread = threading.Thread(target=srv.serve_forever, daemon=True)
    thread.start()

    try:
        with tempfile.TemporaryDirectory(prefix="db-physics-", ignore_cleanup_errors=True) as td:
            d = Path(td)
            env = os.environ.copy()
            env["XDG_CONFIG_HOME"] = str(d / "cfg")
            env["XDG_CACHE_HOME"] = str(d / "cache")
            (d / "cfg").mkdir()
            (d / "cache").mkdir()

            for page in ("index.html", "data.html", "pitman/index.html", "mechinterp/neurons.html", "reports/explorer.html"):
                ud = d / page.replace("/", "_")
                dom = subprocess.check_output(
                    [
                        chromium,
                        "--headless=new",
                        "--disable-gpu",
                        "--no-sandbox",
                        "--disable-dev-shm-usage",
                        "--disable-crash-reporter",
                        f"--user-data-dir={ud}",
                        "--window-size=1440,1200",
                        "--virtual-time-budget=2000",
                        "--dump-dom",
                        f"http://127.0.0.1:{port}/{page}",
                    ],
                    env=env,
                    stderr=subprocess.DEVNULL,
                    text=True,
                    timeout=90,
                )
                m = re.search(r"<title>__DB_PROBE__(.*?)</title>", dom)
                assert m, f"Physics probe did not execute on {page}"
                payload = json.loads(m.group(1).replace("&quot;", '"').replace("&amp;", "&"))
                assert not payload["errs"], f"JS runtime errors on {page}: {payload['errs']}"
                assert not payload["docOv"], f"Horizontal document overflow at 1440px on {page}"
                assert not payload["brokenImgs"], f"Broken eager images on {page}: {payload['brokenImgs']}"
                if page in ("index.html", "data.html"):
                    overflowing = [t for t in payload["tbls"] if t["ov"]]
                    assert not overflowing, f"Desktop table horizontal overflow on {page}: {overflowing}"
                    assert payload["hasSiteData"], f"window.DESERET_SITE_DATA did not load on {page}"
                    assert payload["v03Rows"] >= 6, f"v0.3 table failed to render on {page}"
                if page == "data.html":
                    assert payload["v03Rows"] == 16
                    assert payload["v01Rows"] == 48
                if page == "pitman/index.html":
                    pm = payload["pitmanOk"]
                    assert pm is not None, "window.PITMAN_ENGINE did not load on pitman/index.html"
                    assert pm["rDownDx"] > 0 and pm["rDownDy"] > 0, f"R_DOWN diagonal inverted: {pm}"
                    assert pm["hasTreasure"] is True and pm["lexCount"] >= 95
    finally:
        srv.shutdown()

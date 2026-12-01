"""Canonical 1840s-1850s Pitman phonographic specification and JS bundle exporter.

Single source of truth for:
  - All 26 Pitman consonant strokes (geometry, direction, voicing pair, trainer metadata)
  - All 96 historical pioneer/sermon lexicon entries (position + consonant outline)
  - Deterministic phonetic-orthographic fallback rules
  - Stage 2 outline-ambiguity lattice priors

Consumed by:
  - Python: `deseretbench.pitman.synth`, `deseretbench.pitman.decoder`, `deseretbench.pitman.eval`
  - Browser: generated `pitman/pitman-spec.js` (`window.PITMAN_ENGINE`), consumed by both
    `pitman/pitman-page.js` and `pitman/pitman-trainer.js` so all three render identical
    stroke geometry (including down-right `R_DOWN`) and identical 96-word outlines.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

ROOT = Path(__file__).resolve().parent.parent.parent
SPEC_PATH = ROOT / "data" / "pitman" / "pitman_spec.json"
DEFAULT_JS_OUT = ROOT / "pitman" / "pitman-spec.js"


@dataclass(frozen=True)
class StrokeSpec:
    """Geometric specification of a single Pitman consonant stroke."""

    symbol: str
    kind: str  # "straight", "arc", "hook_straight", "circle_straight", "circle"
    weight: str  # "light" or "heavy"
    dx: float  # unit chord delta x (right = +)
    dy: float  # unit chord delta y (down = +)
    bulge: float = 0.0  # signed perpendicular sagitta (+ = right of direction vector)
    direction: str = "down"  # "down", "up", "horiz", "attach"
    pair_mate: Optional[str] = None


def load_pitman_spec(path: Path = SPEC_PATH) -> Dict[str, Any]:
    """Load the canonical Pitman specification JSON."""
    return json.loads(path.read_text(encoding="utf-8"))


def build_stroke_inventory(spec: Optional[Dict[str, Any]] = None) -> Dict[str, StrokeSpec]:
    data = spec or load_pitman_spec()
    inv: Dict[str, StrokeSpec] = {}
    for sym, entry in data["strokes"].items():
        inv[sym] = StrokeSpec(
            symbol=sym,
            kind=str(entry["kind"]),
            weight=str(entry["weight"]),
            dx=float(entry["dx"]),
            dy=float(entry["dy"]),
            bulge=float(entry.get("bulge", 0.0)),
            direction=str(entry["direction"]),
            pair_mate=entry.get("pair_mate"),
        )
    return inv


def build_paired_consonants(spec: Optional[Dict[str, Any]] = None) -> List[Tuple[str, str]]:
    data = spec or load_pitman_spec()
    return [(pair[0], pair[1]) for pair in data["paired_consonants"]]


def build_lexicon(spec: Optional[Dict[str, Any]] = None) -> Dict[str, Tuple[int, Tuple[str, ...]]]:
    data = spec or load_pitman_spec()
    out: Dict[str, Tuple[int, Tuple[str, ...]]] = {}
    for word, pair in data["lexicon"].items():
        out[str(word)] = (int(pair[0]), tuple(str(s) for s in pair[1]))
    return out


def render_pitman_engine_js(spec: Optional[Dict[str, Any]] = None) -> str:
    """Render the self-contained browser Pitman engine module (`pitman/pitman-spec.js`).

    Generated from `data/pitman/pitman_spec.json` so Python synthesis, the interactive
    3-channel canvas, and the 1852 alphabet SVG trainer share ONE canonical stroke
    geometry and ONE 96-word lexicon.
    """
    data = spec or load_pitman_spec()
    spec_json = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    return f"""/* AUTO-GENERATED from data/pitman/pitman_spec.json by deseretbench.pitman.spec.
 * Do not hand-edit; regenerate with `python -m deseretbench.build_site`.
 * Single canonical browser Pitman engine shared by pitman-page.js and pitman-trainer.js.
 */
(function (root) {{
  "use strict";

  const SPEC = {spec_json};

  const STROKE_INVENTORY = {{}};
  for (const [sym, s] of Object.entries(SPEC.strokes)) {{
    STROKE_INVENTORY[sym] = {{
      sym,
      kind: s.kind,
      weight: s.weight,
      dx: s.dx,
      dy: s.dy,
      bulge: s.bulge,
      dir: s.direction,
      mate: s.pair_mate || null,
      name: s.name || sym,
      sound: s.sound || "",
      dirLabel: s.dir_label || "",
      group: s.group || null
    }};
  }}

  const LEXICON = SPEC.lexicon;
  const LATTICE_DATA = SPEC.stage2_lattice;
  const FALLBACK_DIGRAPHS = SPEC.fallback_digraphs;
  const FALLBACK_MAP = SPEC.fallback_map;

  const CONSONANT_GROUPS = SPEC.trainer_groups.map((grp) => ({{
    title: grp.title,
    note: grp.note,
    items: grp.symbols.map((sym) => {{
      const st = STROKE_INVENTORY[sym];
      return {{
        symbol: sym,
        name: st.name,
        sound: st.sound,
        weight: st.weight,
        dir: st.dirLabel
      }};
    }})
  }}));

  function encodePhrase(phrase, posMode) {{
    const words = (phrase || "").trim().split(/\\s+/).slice(0, 10);
    const out = [];
    for (const raw of words) {{
      const clean = raw.toLowerCase().replace(/[^a-z]/g, "");
      if (!clean) continue;
      let pos = 2;
      let strokes = [];
      if (Object.prototype.hasOwnProperty.call(LEXICON, clean)) {{
        pos = LEXICON[clean][0];
        strokes = LEXICON[clean][1].slice();
      }} else {{
        for (const ch of clean) {{
          if ("ai".includes(ch)) {{ pos = 1; break; }}
          if ("eo".includes(ch)) {{ pos = 2; break; }}
          if ("u".includes(ch)) {{ pos = 3; break; }}
        }}
        let i = 0;
        while (i < clean.length) {{
          const dg = clean.slice(i, i + 2);
          if (Object.prototype.hasOwnProperty.call(FALLBACK_DIGRAPHS, dg)) {{
            strokes.push(FALLBACK_DIGRAPHS[dg]);
            i += 2;
          }} else {{
            const tok = FALLBACK_MAP[clean[i]];
            if (tok && strokes[strokes.length - 1] !== tok) strokes.push(tok);
            i += 1;
          }}
        }}
        if (!strokes.length) strokes = ["T"];
      }}
      if (posMode === "2pos" && pos === 3) pos = 2;
      out.push({{ word: clean, pos, strokes }});
    }}
    if (!out.length) out.push({{ word: "peace", pos: 1, strokes: ["P", "S_CIRCLE"] }});
    return out;
  }}

  function sampleStrokePts(specOrSym, sx, sy, scale, numPts) {{
    const spec = typeof specOrSym === "string" ? STROKE_INVENTORY[specOrSym] : specOrSym;
    const n = numPts || 28;
    if (spec.kind === "circle") {{
      const r = 0.145 * scale;
      const cx = sx + r * 0.75;
      const cy = sy - r * 0.75;
      const pts = [];
      for (let k = 0; k <= n; k++) {{
        const th = (2 * Math.PI * k) / n;
        pts.push([cx + r * Math.cos(th), cy + r * Math.sin(th)]);
      }}
      return {{ pts, end: [sx + 0.18 * scale, sy] }};
    }}
    const dx = spec.dx * scale;
    const dy = spec.dy * scale;
    const ex = sx + dx;
    const ey = sy + dy;
    const len = Math.hypot(dx, dy) + 1e-9;
    const nx = -dy / len;
    const ny = dx / len;
    const pts = [];
    if (spec.kind === "hook_straight") {{
      const hr = 0.13 * scale;
      const sign = spec.bulge >= 0 ? 1 : -1;
      const hx = sx + sign * nx * hr;
      const hy = sy + sign * ny * hr;
      for (let k = 0; k < 9; k++) {{
        const ang = Math.PI * (1 - k / 8);
        pts.push([
          hx - sign * nx * hr * Math.cos(ang) - (dx / len) * hr * Math.sin(ang),
          hy - sign * ny * hr * Math.cos(ang) - (dy / len) * hr * Math.sin(ang)
        ]);
      }}
      for (let k = 1; k <= n; k++) pts.push([sx + dx * (k / n), sy + dy * (k / n)]);
      return {{ pts, end: [ex, ey] }};
    }}
    if (spec.kind === "circle_straight") {{
      const r = 0.135 * scale;
      const cx = sx - nx * r;
      const cy = sy - ny * r;
      for (let k = 0; k < 15; k++) {{
        const th = (2 * Math.PI * k) / 14;
        pts.push([cx + r * Math.cos(th), cy + r * Math.sin(th)]);
      }}
      for (let k = 1; k <= n; k++) pts.push([sx + dx * (k / n), sy + dy * (k / n)]);
      return {{ pts, end: [ex, ey] }};
    }}
    const mx = 0.5 * (sx + ex) + spec.bulge * scale * nx * 2.0;
    const my = 0.5 * (sy + ey) + spec.bulge * scale * ny * 2.0;
    for (let k = 0; k <= n; k++) {{
      const t = k / n;
      const omt = 1 - t;
      pts.push([
        omt * omt * sx + 2 * omt * t * mx + t * t * ex,
        omt * omt * sy + 2 * omt * t * my + t * t * ey
      ]);
    }}
    return {{ pts, end: [ex, ey] }};
  }}

  function initialAnchorY(strokes, pos, baseY, scale) {{
    let first = STROKE_INVENTORY[strokes[0]];
    for (const sym of strokes) {{
      if (sym !== "S_CIRCLE") {{ first = STROKE_INVENTORY[sym]; break; }}
    }}
    if (first.dir === "horiz") {{
      if (pos === 1) return baseY - 0.72 * scale;
      if (pos === 2) return baseY - 0.04 * scale;
      return baseY + 0.52 * scale;
    }}
    if (first.dir === "down") {{
      const dy = first.dy * scale;
      if (pos === 1) return baseY - dy - 0.34 * scale;
      if (pos === 2) return baseY - dy;
      return baseY - 0.48 * dy;
    }}
    if (pos === 1) return baseY - 0.34 * scale;
    if (pos === 2) return baseY;
    return baseY + 0.42 * scale;
  }}

  function arrowHeadSVG(x, y, angRad, color) {{
    const len = 5.5;
    const a1 = angRad + Math.PI * 0.82;
    const a2 = angRad - Math.PI * 0.82;
    const x1 = (x + len * Math.cos(a1)).toFixed(1);
    const y1 = (y + len * Math.sin(a1)).toFixed(1);
    const x2 = (x + len * Math.cos(a2)).toFixed(1);
    const y2 = (y + len * Math.sin(a2)).toFixed(1);
    return (
      '<path d="M' + x1 + "," + y1 + " L" + x.toFixed(1) + "," + y.toFixed(1) +
      " L" + x2 + "," + y2 +
      '" fill="none" stroke="' + color +
      '" stroke-width="1.35" stroke-linecap="round" stroke-linejoin="round" opacity="0.72"/>'
    );
  }}

  function renderConsonantSVG(specOrItem, edtMode) {{
    const sym = typeof specOrItem === "string"
      ? specOrItem
      : (specOrItem.symbol || specOrItem.sym);
    const st = STROKE_INVENTORY[sym] || STROKE_INVENTORY.K;
    const c = edtMode ? (st.weight === "heavy" ? "#d61f1f" : "#145cff") : "#1f1b16";
    const sw = st.weight === "heavy" ? 5.0 : 1.9;
    const scale = 42.0;
    const sampled = sampleStrokePts(st, 0, 0, scale, 24);
    const pts = sampled.pts;
    let minX = Infinity, maxX = -Infinity, minY = Infinity, maxY = -Infinity;
    for (const [px, py] of pts) {{
      if (px < minX) minX = px;
      if (px > maxX) maxX = px;
      if (py < minY) minY = py;
      if (py > maxY) maxY = py;
    }}
    const ox = 38.0 - 0.5 * (minX + maxX);
    const oy = 32.0 - 0.5 * (minY + maxY);
    const shifted = pts.map(([px, py]) => [px + ox, py + oy]);
    const dAttr = shifted.map(([px, py], idx) =>
      (idx === 0 ? "M" : "L") + px.toFixed(1) + "," + py.toFixed(1)
    ).join(" ");
    const pPrev = shifted[Math.max(0, shifted.length - 4)];
    const pLast = shifted[shifted.length - 1];
    const ang = Math.atan2(pLast[1] - pPrev[1], pLast[0] - pPrev[0]);
    const ax = Math.max(8, Math.min(68, pLast[0] + Math.cos(ang) * 7.5));
    const ay = Math.max(8, Math.min(56, pLast[1] + Math.sin(ang) * 7.5));
    return (
      '<svg class="pt-svg" viewBox="0 0 76 64" width="76" height="64" aria-hidden="true">' +
      '<line x1="8" y1="52" x2="68" y2="52" stroke="#0f9f4f" stroke-width="1" opacity="0.55"/>' +
      '<path d="' + dAttr + '" fill="none" stroke="' + c + '" stroke-width="' + sw +
      '" stroke-linecap="round" stroke-linejoin="round"/>' +
      arrowHeadSVG(ax, ay, ang, "#6c6257") +
      "</svg>"
    );
  }}

  root.PITMAN_ENGINE = {{
    SPEC,
    STROKE_INVENTORY,
    LEXICON,
    LATTICE_DATA,
    CONSONANT_GROUPS,
    encodePhrase,
    sampleStrokePts,
    initialAnchorY,
    renderConsonantSVG
  }};
}})(typeof window !== "undefined" ? window : globalThis);
"""


def export_pitman_js(out_path: Path = DEFAULT_JS_OUT, spec_path: Path = SPEC_PATH) -> Path:
    spec = load_pitman_spec(spec_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(render_pitman_engine_js(spec), encoding="utf-8")
    return out_path

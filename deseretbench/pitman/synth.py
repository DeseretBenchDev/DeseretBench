"""1840s-1850s Pitman phonographic stroke synthesizer and 3-channel HTR feature extractor.

Implements a core pre-1857 Pitman Phonography (George D. Watt era) stroke inventory:
- All 16 paired light/heavy consonants (8 straight + 8 curved quarter-circle arcs):
  P/B, T/D, CH/J, K/G, F/V, TH/DH, S/Z, SH/ZH
- Unpaired and sonorant consonants: M, N, NG (heavy mate of N), L, R_DOWN, R_UP, W, Y, H
- Small S-circle (S_CIRCLE) attachment
- Both 3-position (above, on, through/below) and 1852 9th-edition 2-position (above, on)
  baseline placement modes

Synthesizes aged-ink 19th-century manuscript lines (steel-nib/quill pressure modulation,
ink feathering, rag-paper grain, faint blue-gray ledger baseline with subtle tilt/wobble)
and extracts the deterministic 3-channel ML feature tensor:
  Channel 0: ink_intensity (paper-normalized inverted ink density, blue line suppressed)
  Channel 1: stroke_width_map (exact O(HW) 2D Euclidean distance transform diameter 2*EDT)
  Channel 2: signed_baseline_distance (normalized vertical offset from detected baseline)
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

import numpy as np
from PIL import Image, ImageDraw, ImageFilter


# ---------------------------------------------------------------------------
# 1. Pitman 1840s-1850s Phonographic Stroke Inventory
# ---------------------------------------------------------------------------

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


def _build_stroke_inventory() -> Dict[str, StrokeSpec]:
    """Build the Pitman consonant inventory in unit stroke-length coordinates.

    Geometry follows Isaac Pitman's 1840s-1850s Phonography editions:
    - Straight strokes at 60 deg down-right (P/B), 90 deg vertical (T/D),
      60 deg down-left (CH/J), 0 deg horizontal (K/G), 30 deg up-right (R_UP).
    - Curved quarter-circle arcs with sagitta ratio 0.27 for crisp shorthand legibility.
    """
    c60 = math.cos(math.radians(60.0))
    s60 = math.sin(math.radians(60.0))
    c30 = math.cos(math.radians(30.0))
    s30 = math.sin(math.radians(30.0))
    d45 = math.sqrt(0.5)
    sag = 0.27

    specs = [
        # 8 paired straight strokes (4 light/heavy voicing pairs)
        StrokeSpec("P", "straight", "light", c60, s60, 0.0, "down", "B"),
        StrokeSpec("B", "straight", "heavy", c60, s60, 0.0, "down", "P"),
        StrokeSpec("T", "straight", "light", 0.0, 1.0, 0.0, "down", "D"),
        StrokeSpec("D", "straight", "heavy", 0.0, 1.0, 0.0, "down", "T"),
        StrokeSpec("CH", "straight", "light", -c60, s60, 0.0, "down", "J"),
        StrokeSpec("J", "straight", "heavy", -c60, s60, 0.0, "down", "CH"),
        StrokeSpec("K", "straight", "light", 1.0, 0.0, 0.0, "horiz", "G"),
        StrokeSpec("G", "straight", "heavy", 1.0, 0.0, 0.0, "horiz", "K"),
        # 8 paired curved strokes (4 light/heavy voicing pairs)
        StrokeSpec("F", "arc", "light", d45, d45, sag, "down", "V"),
        StrokeSpec("V", "arc", "heavy", d45, d45, sag, "down", "F"),
        StrokeSpec("TH", "arc", "light", 0.0, 1.0, sag, "down", "DH"),
        StrokeSpec("DH", "arc", "heavy", 0.0, 1.0, sag, "down", "TH"),
        StrokeSpec("S", "arc", "light", 0.0, 1.0, -sag, "down", "Z"),
        StrokeSpec("Z", "arc", "heavy", 0.0, 1.0, -sag, "down", "S"),
        StrokeSpec("SH", "arc", "light", -d45, d45, sag, "down", "ZH"),
        StrokeSpec("ZH", "arc", "heavy", -d45, d45, sag, "down", "SH"),
        # Sonorants, liquids, nasals, aspirates
        StrokeSpec("M", "arc", "light", 1.0, 0.0, -sag, "horiz", None),
        StrokeSpec("N", "arc", "light", 1.0, 0.0, sag, "horiz", "NG"),
        StrokeSpec("NG", "arc", "heavy", 1.0, 0.0, sag, "horiz", "N"),
        StrokeSpec("L", "arc", "light", d45, -d45, sag, "up", None),
        StrokeSpec("R_DOWN", "arc", "light", d45, d45, -sag, "down", None),
        StrokeSpec("R_UP", "straight", "light", c30, -s30, 0.0, "up", None),
        StrokeSpec("W", "hook_straight", "light", c30, -s30, -0.14, "up", None),
        StrokeSpec("Y", "hook_straight", "light", c30, -s30, 0.14, "up", None),
        StrokeSpec("H", "circle_straight", "light", c30, -s30, 0.0, "up", None),
        # Small S-circle attachment
        StrokeSpec("S_CIRCLE", "circle", "light", 0.0, 0.0, 0.0, "attach", None),
    ]
    return {spec.symbol: spec for spec in specs}


STROKE_INVENTORY: Dict[str, StrokeSpec] = _build_stroke_inventory()

PAIRED_CONSONANTS: List[Tuple[str, str]] = [
    ("P", "B"),
    ("T", "D"),
    ("CH", "J"),
    ("K", "G"),
    ("F", "V"),
    ("TH", "DH"),
    ("S", "Z"),
    ("SH", "ZH"),
    ("N", "NG"),
]


# ---------------------------------------------------------------------------
# 2. 19th-Century Pioneer & Sermon Lexicon -> Pitman Outline Encoder
# ---------------------------------------------------------------------------

# Reporting-style lexicon mapping lowercase English words -> (position 1|2|3, strokes).
# Position 1 = above line, 2 = on line, 3 = through/below line.
# In 1852 9th-edition 2-position mode ("2pos"), position 3 folds onto position 2 (on line).
HISTORICAL_PITMAN_LEXICON: Dict[str, Tuple[int, Tuple[str, ...]]] = {
    "the": (2, ("DH",)),
    "of": (1, ("V",)),
    "to": (3, ("T",)),
    "in": (1, ("N",)),
    "and": (1, ("N", "D")),
    "a": (2, ("K",)),
    "we": (1, ("W",)),
    "they": (2, ("DH",)),
    "them": (2, ("DH", "M")),
    "this": (2, ("DH", "S_CIRCLE")),
    "that": (1, ("DH", "T")),
    "with": (1, ("W", "TH")),
    "at": (1, ("T",)),
    "on": (1, ("N",)),
    "for": (2, ("F", "R_DOWN")),
    "by": (1, ("B",)),
    "from": (2, ("F", "R_DOWN", "M")),
    "is": (1, ("S_CIRCLE", "Z")),
    "was": (2, ("W", "Z")),
    "shall": (2, ("SH",)),
    "will": (1, ("L",)),
    "have": (2, ("V",)),
    "had": (3, ("D",)),
    "came": (2, ("K", "M")),
    "come": (2, ("K", "M")),
    "gave": (2, ("G", "V")),
    "give": (1, ("G", "V")),
    "spoke": (2, ("S_CIRCLE", "P", "K")),
    "speak": (1, ("S_CIRCLE", "P", "K")),
    "bring": (1, ("B", "R_UP", "NG")),
    "build": (3, ("B", "L", "D")),
    "walk": (1, ("W", "K")),
    "stand": (1, ("S_CIRCLE", "T", "N", "D")),
    "judge": (2, ("J", "J")),
    "teach": (1, ("T", "CH")),
    "vision": (1, ("V", "ZH", "N")),
    "measure": (2, ("M", "ZH", "R_DOWN")),
    "people": (1, ("P", "P", "L")),
    "valley": (1, ("V", "L")),
    "faith": (2, ("F", "TH")),
    "bread": (2, ("B", "R_UP", "D")),
    "water": (1, ("W", "T", "R_DOWN")),
    "camp": (1, ("K", "M", "P")),
    "god": (1, ("G", "D")),
    "lord": (1, ("L", "R_DOWN", "D")),
    "peace": (1, ("P", "S_CIRCLE")),
    "strength": (2, ("S_CIRCLE", "T", "R_UP", "NG", "TH")),
    "day": (2, ("D",)),
    "house": (3, ("H", "S_CIRCLE")),
    "mountains": (3, ("M", "N", "T", "N", "S_CIRCLE")),
    "brother": (2, ("B", "R_UP", "DH", "R_DOWN")),
    "young": (2, ("Y", "NG")),
    "saints": (2, ("S_CIRCLE", "N", "T", "S_CIRCLE")),
    "noon": (3, ("N", "N")),
    "church": (2, ("CH", "R_DOWN", "CH")),
    "truth": (3, ("T", "R_UP", "TH")),
    "zion": (1, ("Z", "N")),
    "earth": (2, ("R_DOWN", "TH")),
    "heaven": (2, ("H", "V", "N")),
    "spirit": (1, ("S_CIRCLE", "P", "R_UP", "T")),
    "heart": (1, ("H", "R_DOWN", "T")),
    "hand": (1, ("H", "N", "D")),
    "land": (1, ("L", "N", "D")),
    "song": (1, ("S_CIRCLE", "NG")),
    "path": (1, ("P", "TH")),
    "voice": (1, ("V", "S_CIRCLE")),
    "joy": (1, ("J",)),
    "gold": (2, ("G", "L", "D")),
    "good": (3, ("G", "D")),
    "bad": (1, ("B", "D")),
    "book": (3, ("B", "K")),
    "page": (2, ("P", "J")),
    "chief": (1, ("CH", "F")),
    "bishop": (1, ("B", "SH", "P")),
    "zeal": (1, ("Z", "L")),
    "treasure": (2, ("T", "R_UP", "ZH", "R_DOWN")),
    "morning": (1, ("M", "R_DOWN", "N", "NG")),
    "evening": (1, ("V", "N", "NG")),
    "journey": (2, ("J", "R_DOWN", "N")),
    "desert": (2, ("D", "Z", "R_DOWN", "T")),
    "wagon": (1, ("W", "G", "N")),
    "river": (1, ("R_UP", "V", "R_DOWN")),
    "field": (1, ("F", "L", "D")),
    "seed": (1, ("S_CIRCLE", "D")),
    "harvest": (1, ("H", "R_DOWN", "V", "S_CIRCLE", "T")),
    "counsel": (3, ("K", "N", "S_CIRCLE", "L")),
    "king": (1, ("K", "NG")),
    "deep": (3, ("D", "P")),
    "keep": (1, ("K", "P")),
    "food": (3, ("F", "D")),
    "wood": (3, ("W", "D")),
    "youth": (3, ("Y", "TH")),
    "see": (1, ("S",)),
    "say": (2, ("S",)),
    "saw": (1, ("S",)),
}


def fallback_word_to_outline(word: str) -> Tuple[int, Tuple[str, ...]]:
    """Deterministic phonetic-orthographic fallback for out-of-lexicon English words."""
    clean = "".join(ch for ch in word.lower() if ch.isalpha())
    if not clean:
        return (2, ("T",))

    # Determine position from first vowel letter (approximate pre-1857 Pitman vowel place)
    pos = 2
    for ch in clean:
        if ch in "ai":
            pos = 1
            break
        if ch in "eo":
            pos = 2
            break
        if ch in "u":
            pos = 3
            break

    tokens: List[str] = []
    i = 0
    while i < len(clean):
        digraph = clean[i : i + 2]
        if digraph == "ch":
            tokens.append("CH")
            i += 2
        elif digraph == "sh":
            tokens.append("SH")
            i += 2
        elif digraph == "th":
            tokens.append("TH")
            i += 2
        elif digraph == "ng":
            tokens.append("NG")
            i += 2
        elif digraph == "zh":
            tokens.append("ZH")
            i += 2
        elif digraph == "ph":
            tokens.append("F")
            i += 2
        else:
            c = clean[i]
            mapping = {
                "p": "P",
                "b": "B",
                "t": "T",
                "d": "D",
                "k": "K",
                "c": "K",
                "g": "G",
                "f": "F",
                "v": "V",
                "s": "S_CIRCLE",
                "z": "Z",
                "j": "J",
                "m": "M",
                "n": "N",
                "l": "L",
                "r": "R_UP",
                "w": "W",
                "y": "Y",
                "h": "H",
                "q": "K",
                "x": "K",
            }
            if c in mapping:
                tok = mapping[c]
                if not tokens or tokens[-1] != tok:
                    tokens.append(tok)
            i += 1

    if not tokens:
        tokens = ["T"]
    return (pos, tuple(tokens))


@dataclass
class WordOutline:
    """Single word encoded as a Pitman baseline position and consonant stroke sequence."""

    word: str
    position: int  # 1, 2, or 3 (in 2pos mode, only 1 or 2)
    strokes: Tuple[str, ...]

    def to_token_string(self) -> str:
        return f"<POS_{self.position}> " + " ".join(self.strokes)


def encode_phrase(phrase: str, position_mode: str = "3pos") -> List[WordOutline]:
    """Encode an English phrase into a sequence of Pitman WordOutlines.

    Args:
        phrase: Input English string.
        position_mode: "3pos" (above/on/through-below) or "2pos" (1852 9th-edition
            two-position writing where 3rd-place vowels rest on the line as POS_2).
    """
    if position_mode not in ("3pos", "2pos"):
        raise ValueError(f"position_mode must be '3pos' or '2pos', got {position_mode!r}")

    outlines: List[WordOutline] = []
    for raw in phrase.strip().split():
        clean = "".join(ch for ch in raw.lower() if ch.isalpha())
        if not clean:
            continue
        if clean in HISTORICAL_PITMAN_LEXICON:
            pos, strokes = HISTORICAL_PITMAN_LEXICON[clean]
        else:
            pos, strokes = fallback_word_to_outline(clean)
        if position_mode == "2pos" and pos == 3:
            pos = 2
        outlines.append(WordOutline(word=clean, position=pos, strokes=strokes))
    return outlines


# ---------------------------------------------------------------------------
# 3. Dip-Pen / Quill Rendering Engine
# ---------------------------------------------------------------------------

@dataclass
class StrokeAnnotation:
    """Ground-truth geometric annotation for one rendered stroke."""

    outline_index: int
    word: str
    position: int
    symbol: str
    weight: str
    kind: str
    bbox: Tuple[int, int, int, int]  # (x0, y0, x1, y1)
    sample_points: List[Tuple[float, float]]
    target_width_px: float


@dataclass
class RenderedLine:
    """Rendered synthetic Pitman manuscript line and its ground-truth metadata."""

    phrase: str
    token_sequence: str
    position_mode: str
    image_rgb: np.ndarray  # (H, W, 3) uint8 aged-paper manuscript
    baseline_y: np.ndarray  # (W,) float32 true baseline y(x)
    stroke_scale_px: float
    outlines: List[WordOutline]
    annotations: List[StrokeAnnotation]


def _sample_stroke_points(
    spec: StrokeSpec,
    start_x: float,
    start_y: float,
    scale: float,
    num_pts: int = 36,
) -> Tuple[List[Tuple[float, float]], Tuple[float, float]]:
    """Sample centerline points (x, y) for a stroke starting at (start_x, start_y)."""
    if spec.kind == "circle":
        r = 0.145 * scale
        cx = start_x + r * 0.75
        cy = start_y - r * 0.75
        pts = []
        for k in range(num_pts + 1):
            theta = 2.0 * math.pi * k / num_pts
            pts.append((cx + r * math.cos(theta), cy + r * math.sin(theta)))
        return pts, (start_x + 0.18 * scale, start_y)

    dx = spec.dx * scale
    dy = spec.dy * scale
    end_x = start_x + dx
    end_y = start_y + dy
    chord_len = math.hypot(dx, dy) + 1e-9
    nx = -dy / chord_len
    ny = dx / chord_len

    pts: List[Tuple[float, float]] = []

    if spec.kind == "hook_straight":
        hook_r = 0.13 * scale
        sign = 1.0 if spec.bulge >= 0 else -1.0
        hx = start_x + sign * nx * hook_r
        hy = start_y + sign * ny * hook_r
        for k in range(10):
            t = k / 9.0
            ang = math.pi * (1.0 - t)
            px = hx - sign * nx * hook_r * math.cos(ang) - (dx / chord_len) * hook_r * math.sin(ang)
            py = hy - sign * ny * hook_r * math.cos(ang) - (dy / chord_len) * hook_r * math.sin(ang)
            pts.append((px, py))
        for k in range(1, num_pts + 1):
            t = k / num_pts
            pts.append((start_x + dx * t, start_y + dy * t))
        return pts, (end_x, end_y)

    if spec.kind == "circle_straight":
        r = 0.135 * scale
        cx = start_x - nx * r
        cy = start_y - ny * r
        for k in range(16):
            theta = 2.0 * math.pi * k / 15.0
            pts.append((cx + r * math.cos(theta), cy + r * math.sin(theta)))
        for k in range(1, num_pts + 1):
            t = k / num_pts
            pts.append((start_x + dx * t, start_y + dy * t))
        return pts, (end_x, end_y)

    mx = 0.5 * (start_x + end_x) + spec.bulge * scale * nx * 2.0
    my = 0.5 * (start_y + end_y) + spec.bulge * scale * ny * 2.0
    for k in range(num_pts + 1):
        t = k / num_pts
        omt = 1.0 - t
        px = omt * omt * start_x + 2.0 * omt * t * mx + t * t * end_x
        py = omt * omt * start_y + 2.0 * omt * t * my + t * t * end_y
        pts.append((px, py))
    return pts, (end_x, end_y)


def _compute_outline_initial_anchor(
    strokes: Sequence[str],
    position: int,
    baseline_y: float,
    scale: float,
) -> float:
    """Compute starting y-coordinate for an outline's first stroke relative to baseline."""
    first_full = None
    for sym in strokes:
        if sym != "S_CIRCLE":
            first_full = STROKE_INVENTORY[sym]
            break
    if first_full is None:
        first_full = STROKE_INVENTORY[strokes[0]]

    if first_full.direction == "horiz":
        if position == 1:
            return baseline_y - 0.72 * scale
        if position == 2:
            return baseline_y - 0.04 * scale
        return baseline_y + 0.52 * scale

    if first_full.direction == "down":
        dy = first_full.dy * scale
        if position == 1:
            return baseline_y - dy - 0.40 * scale
        if position == 2:
            return baseline_y - dy
        return baseline_y - 0.45 * dy

    dy = first_full.dy * scale
    if position == 1:
        return baseline_y - 0.42 * scale
    if position == 2:
        return baseline_y
    return baseline_y - 0.52 * dy


def _draw_variable_width_stroke(
    ink_alpha: Image.Image,
    pts: List[Tuple[float, float]],
    base_width: float,
    is_heavy: bool,
    rng: np.random.Generator,
    intensity: float,
) -> None:
    """Draw a stroke onto an 8-bit grayscale ink mask with dip-pen pressure modulation."""
    draw = ImageDraw.Draw(ink_alpha)
    n = len(pts)
    if n < 2:
        return

    val = int(np.clip(intensity * 255.0, 90, 255))
    jitter_w = float(rng.uniform(-0.18, 0.18))

    for i in range(n - 1):
        t = (i + 0.5) / (n - 1)
        if is_heavy:
            pressure = 0.72 + 0.36 * math.sin(math.pi * t) ** 0.55
        else:
            pressure = 0.90 + 0.14 * math.sin(math.pi * t)
        w = max(1.4, (base_width + jitter_w) * pressure)
        r = 0.5 * w
        x0, y0 = pts[i]
        x1, y1 = pts[i + 1]

        seg_len = math.hypot(x1 - x0, y1 - y0)
        steps = max(2, int(math.ceil(seg_len * 1.5)))
        for s in range(steps + 1):
            u = s / steps
            cx = x0 + (x1 - x0) * u
            cy = y0 + (y1 - y0) * u
            draw.ellipse((cx - r, cy - r, cx + r, cy + r), fill=val)


def render_pitman_line(
    phrase: str,
    seed: int = 42,
    stroke_scale_px: float = 48.0,
    light_width_px: float = 2.6,
    heavy_width_px: float = 7.4,
    line_height_px: int = 196,
    add_degradation: bool = True,
    position_mode: str = "3pos",
) -> RenderedLine:
    """Render an English phrase as an aged-ink Pitman shorthand manuscript line."""
    rng = np.random.default_rng(seed)
    outlines = encode_phrase(phrase, position_mode=position_mode)
    token_seq = " <SPACE> ".join(o.to_token_string() for o in outlines)

    cursor_x = 42.0
    baseline_center = line_height_px * 0.54
    word_gap = 0.85 * stroke_scale_px

    planned_strokes: List[Tuple[int, WordOutline, StrokeSpec, List[Tuple[float, float]], float]] = []

    for outline_idx, outline in enumerate(outlines):
        local_base_y = baseline_center + float(rng.uniform(-1.2, 1.2))
        cur_x = cursor_x
        cur_y = _compute_outline_initial_anchor(
            outline.strokes, outline.position, local_base_y, stroke_scale_px
        )
        outline_max_x = cur_x

        for sym in outline.strokes:
            spec = STROKE_INVENTORY[sym]
            local_scale = stroke_scale_px * float(rng.uniform(0.95, 1.05))
            pts, (end_x, end_y) = _sample_stroke_points(spec, cur_x, cur_y, local_scale)

            if add_degradation and len(pts) > 2:
                jx = float(rng.normal(0.0, 0.35))
                jy = float(rng.normal(0.0, 0.35))
                pts = [
                    (
                        px + jx * math.sin(math.pi * idx / (len(pts) - 1)),
                        py + jy * math.sin(math.pi * idx / (len(pts) - 1)),
                    )
                    for idx, (px, py) in enumerate(pts)
                ]

            if spec.weight == "heavy":
                w_px = heavy_width_px * float(rng.uniform(0.92, 1.08))
            else:
                w_px = light_width_px * float(rng.uniform(0.92, 1.08))

            planned_strokes.append((outline_idx, outline, spec, pts, w_px))
            outline_max_x = max(outline_max_x, max(p[0] for p in pts))
            cur_x, cur_y = end_x, end_y

        cursor_x = max(outline_max_x + word_gap, cursor_x + 1.15 * stroke_scale_px)

    width_px = int(math.ceil(cursor_x + 42.0))
    height_px = int(line_height_px)

    xs = np.arange(width_px, dtype=np.float32)
    slope = float(rng.uniform(-0.0025, 0.0025)) if add_degradation else 0.0
    wave_amp = float(rng.uniform(0.5, 1.6)) if add_degradation else 0.0
    wave_phase = float(rng.uniform(0.0, 2.0 * math.pi))
    baseline_y = (
        baseline_center
        + slope * (xs - width_px * 0.5)
        + wave_amp * np.sin(2.0 * np.pi * xs / max(width_px, 200) + wave_phase)
    ).astype(np.float32)

    ink_mask = Image.new("L", (width_px, height_px), 0)
    annotations: List[StrokeAnnotation] = []

    for outline_idx, outline, spec, raw_pts, w_px in planned_strokes:
        mid_x = int(np.clip(round(0.5 * (raw_pts[0][0] + raw_pts[-1][0])), 0, width_px - 1))
        dy_shift = float(baseline_y[mid_x] - baseline_center)
        pts = [(px, py + dy_shift) for (px, py) in raw_pts]

        ink_strength = float(rng.uniform(0.84, 0.98)) if add_degradation else 0.95
        _draw_variable_width_stroke(
            ink_mask,
            pts,
            w_px,
            is_heavy=(spec.weight == "heavy"),
            rng=rng,
            intensity=ink_strength,
        )

        pad = int(math.ceil(w_px * 0.7 + 2))
        xs_p = [p[0] for p in pts]
        ys_p = [p[1] for p in pts]
        bbox = (
            max(0, int(math.floor(min(xs_p))) - pad),
            max(0, int(math.floor(min(ys_p))) - pad),
            min(width_px - 1, int(math.ceil(max(xs_p))) + pad),
            min(height_px - 1, int(math.ceil(max(ys_p))) + pad),
        )
        annotations.append(
            StrokeAnnotation(
                outline_index=outline_idx,
                word=outline.word,
                position=outline.position,
                symbol=spec.symbol,
                weight=spec.weight,
                kind=spec.kind,
                bbox=bbox,
                sample_points=pts,
                target_width_px=w_px,
            )
        )

    if add_degradation:
        ink_mask = ink_mask.filter(ImageFilter.GaussianBlur(radius=0.55))

    ink_arr = np.asarray(ink_mask, dtype=np.float32) / 255.0

    paper = np.zeros((height_px, width_px, 3), dtype=np.float32)
    base_rgb = np.array([239.0, 230.0, 209.0], dtype=np.float32)
    paper[:] = base_rgb

    if add_degradation:
        yy, xx = np.mgrid[0:height_px, 0:width_px].astype(np.float32)
        illum = (
            1.0
            - 0.05 * ((xx / width_px - 0.5) ** 2)
            - 0.04 * ((yy / height_px - 0.5) ** 2)
            + 0.02 * np.sin(xx * 0.015 + yy * 0.02)
        )
        paper *= illum[:, :, None]

        grain = rng.normal(0.0, 3.8, size=(height_px, width_px, 1)).astype(np.float32)
        paper += grain

        n_specks = max(3, width_px // 90)
        for _ in range(n_specks):
            sx = int(rng.integers(4, max(5, width_px - 4)))
            sy = int(rng.integers(4, max(5, height_px - 4)))
            paper[sy - 1 : sy + 2, sx - 1 : sx + 2] -= rng.uniform(10.0, 22.0)

    ruled_color = np.array([174.0, 192.0, 204.0], dtype=np.float32)
    for x in range(width_px):
        by = int(round(baseline_y[x]))
        if 1 <= by < height_px - 1:
            paper[by, x] = 0.68 * paper[by, x] + 0.32 * ruled_color
            paper[by + 1, x] = 0.85 * paper[by + 1, x] + 0.15 * ruled_color

    ink_rgb = np.array([40.0, 31.0, 24.0], dtype=np.float32)
    if add_degradation:
        ink_var = rng.normal(0.0, 5.0, size=(height_px, width_px, 1)).astype(np.float32)
    else:
        ink_var = 0.0
    alpha = np.clip(ink_arr, 0.0, 1.0)[:, :, None]
    composite = (1.0 - alpha) * paper + alpha * (ink_rgb + ink_var)
    image_rgb = np.clip(composite, 0.0, 255.0).astype(np.uint8)

    return RenderedLine(
        phrase=phrase,
        token_sequence=token_seq,
        position_mode=position_mode,
        image_rgb=image_rgb,
        baseline_y=baseline_y,
        stroke_scale_px=stroke_scale_px,
        outlines=outlines,
        annotations=annotations,
    )


# ---------------------------------------------------------------------------
# 4. Exact O(HW) Felzenszwalb-Huttenlocher 2D EDT & 3-Channel Feature Extractor
# ---------------------------------------------------------------------------

def _edt_1d(f: np.ndarray) -> np.ndarray:
    """Felzenszwalb & Huttenlocher exact O(N) 1D squared Euclidean distance transform."""
    n = f.shape[0]
    v = np.zeros(n, dtype=np.int32)
    z = np.zeros(n + 1, dtype=np.float64)
    k = 0
    v[0] = 0
    z[0] = -np.inf
    z[1] = np.inf

    for q in range(1, n):
        fq = f[q]
        while True:
            vk = v[k]
            s = ((fq + q * q) - (f[vk] + vk * vk)) / (2.0 * (q - vk))
            if s <= z[k]:
                k -= 1
            else:
                break
        k += 1
        v[k] = q
        z[k] = s
        z[k + 1] = np.inf

    out = np.empty(n, dtype=np.float64)
    k = 0
    for q in range(n):
        while z[k + 1] < q:
            k += 1
        dq = q - v[k]
        out[q] = dq * dq + f[v[k]]
    return out


def exact_euclidean_distance_transform(binary_fg: np.ndarray) -> np.ndarray:
    """Compute exact 2D Euclidean distance from foreground (True) to nearest background (False).

    Runs in O(HW) using separable Felzenszwalb-Huttenlocher parabola envelopes.
    Returns float32 array of shape (H, W).
    """
    fg = binary_fg.astype(bool)
    h, w = fg.shape
    inf_val = float(h * h + w * w + 1)
    grid = np.where(fg, inf_val, 0.0)

    tmp = np.empty_like(grid)
    for x in range(w):
        tmp[:, x] = _edt_1d(grid[:, x])

    out_sq = np.empty_like(grid)
    for y in range(h):
        out_sq[y, :] = _edt_1d(tmp[y, :])

    return np.sqrt(np.maximum(out_sq, 0.0)).astype(np.float32)


def _estimate_paper_background(gray: np.ndarray, kernel_size: int = 31) -> np.ndarray:
    """Estimate slowly varying paper brightness using morphological closing + box smoothing."""
    pil_g = Image.fromarray(np.clip(gray, 0, 255).astype(np.uint8), mode="L")
    bg = pil_g.filter(ImageFilter.MaxFilter(size=15)).filter(
        ImageFilter.BoxBlur(radius=kernel_size // 2)
    )
    return np.asarray(bg, dtype=np.float32)


def detect_ruled_baseline(image_rgb: np.ndarray) -> np.ndarray:
    """Estimate the ruled baseline y(x) directly from an RGB manuscript line scan."""
    h, w, _ = image_rgb.shape
    rgb = image_rgb.astype(np.float32)
    blue_excess = rgb[:, :, 2] - 0.85 * rgb[:, :, 0]
    row_score = np.median(blue_excess, axis=1)

    y_min = int(h * 0.25)
    y_max = int(h * 0.78)
    best_y = y_min + int(np.argmax(row_score[y_min:y_max]))

    n_tiles = 4
    tile_xs: List[float] = []
    tile_ys: List[float] = []
    for t in range(n_tiles):
        x0 = (t * w) // n_tiles
        x1 = ((t + 1) * w) // n_tiles
        local_score = np.median(
            blue_excess[max(0, best_y - 8) : min(h, best_y + 9), x0:x1], axis=1
        )
        if local_score.size > 0:
            dy = int(np.argmax(local_score))
            tile_xs.append(0.5 * (x0 + x1))
            tile_ys.append(float(max(0, best_y - 8) + dy))

    xs = np.arange(w, dtype=np.float32)
    if len(tile_xs) >= 2:
        coeffs = np.polyfit(np.array(tile_xs), np.array(tile_ys), deg=1)
        return (coeffs[0] * xs + coeffs[1]).astype(np.float32)
    return np.full(w, float(best_y), dtype=np.float32)


@dataclass
class ThreeChannelFeatures:
    """Extracted 3-channel Pitman HTR input tensor and intermediate physical maps."""

    tensor: np.ndarray  # (3, H, W) float32
    ink_intensity: np.ndarray  # (H, W) float32 in [0, 1]
    stroke_width_px: np.ndarray  # (H, W) float32 local diameter in pixels (2 * EDT)
    signed_baseline_dist: np.ndarray  # (H, W) float32 in [-1, 1]
    estimated_baseline_y: np.ndarray  # (W,) float32
    ink_mask: np.ndarray  # (H, W) bool


def extract_three_channel_tensor(
    image_rgb: np.ndarray,
    stroke_scale_px: float = 48.0,
    max_width_norm_px: float = 12.0,
    baseline_y_override: Optional[np.ndarray] = None,
) -> ThreeChannelFeatures:
    """Extract the 3-channel Pitman ML input tensor from a raw RGB line scan.

    Channels:
      Ch 0: ink_intensity [0, 1] (paper-normalized, blue ledger line suppressed)
      Ch 1: stroke_width_map [0, 1] = clip(2 * EDT(ink_mask) / max_width_norm_px, 0, 1)
      Ch 2: signed_baseline_distance [-1, 1] = clip((y - y_base(x)) / (1.5 * L), -1, 1)
    """
    h, w, _ = image_rgb.shape
    rgb = image_rgb.astype(np.float32)

    gray = 0.60 * rgb[:, :, 0] + 0.35 * rgb[:, :, 1] + 0.05 * rgb[:, :, 2]
    bg = _estimate_paper_background(gray, kernel_size=31)

    ink_raw = (bg - gray) / np.maximum(bg, 40.0)
    ink_intensity = np.clip((ink_raw - 0.05) / 0.72, 0.0, 1.0).astype(np.float32)
    ink_mask = ink_intensity >= 0.28

    edt = exact_euclidean_distance_transform(ink_mask)
    stroke_width_px = (2.0 * edt).astype(np.float32)
    stroke_width_norm = np.clip(stroke_width_px / max_width_norm_px, 0.0, 1.0).astype(np.float32)

    if baseline_y_override is not None:
        est_base = baseline_y_override.astype(np.float32)
    else:
        est_base = detect_ruled_baseline(image_rgb)

    yy = np.arange(h, dtype=np.float32)[:, None]
    signed_dist = np.clip(
        (yy - est_base[None, :]) / (1.5 * stroke_scale_px), -1.0, 1.0
    ).astype(np.float32)

    tensor = np.stack([ink_intensity, stroke_width_norm, signed_dist], axis=0).astype(np.float32)

    return ThreeChannelFeatures(
        tensor=tensor,
        ink_intensity=ink_intensity,
        stroke_width_px=stroke_width_px,
        signed_baseline_dist=signed_dist,
        estimated_baseline_y=est_base,
        ink_mask=ink_mask,
    )


def save_diagnostic_strip(
    rendered: RenderedLine,
    features: ThreeChannelFeatures,
    out_path: Path,
) -> None:
    """Save a 4-row diagnostic PNG showing raw ink, Ch 0, Ch 1 EDT width, and Ch 2 baseline."""
    h, w, _ = rendered.image_rgb.shape
    pad = 6

    row0 = rendered.image_rgb.copy()

    ch0 = (255.0 * (1.0 - features.ink_intensity)).astype(np.uint8)
    row1 = np.stack([ch0, ch0, ch0], axis=-1)

    w_norm = features.tensor[1]
    row2 = np.zeros((h, w, 3), dtype=np.uint8)
    row2[~features.ink_mask] = np.array([22, 24, 30], dtype=np.uint8)
    r_ch = np.clip((w_norm - 0.28) / 0.35, 0.0, 1.0)
    g_ch = np.clip(1.0 - np.abs(w_norm - 0.38) / 0.35, 0.0, 1.0) * (w_norm > 0.05)
    b_ch = np.clip((0.45 - w_norm) / 0.35, 0.0, 1.0) * (w_norm > 0.05)
    fg = features.ink_mask
    row2[fg, 0] = (255.0 * r_ch[fg]).astype(np.uint8)
    row2[fg, 1] = (255.0 * g_ch[fg]).astype(np.uint8)
    row2[fg, 2] = (255.0 * b_ch[fg]).astype(np.uint8)

    sdist = features.signed_baseline_dist
    row3 = np.full((h, w, 3), 245, dtype=np.uint8)
    above = np.clip(-sdist, 0.0, 1.0)
    below = np.clip(sdist, 0.0, 1.0)
    row3[:, :, 0] = np.clip(245.0 - 115.0 * above, 0, 255).astype(np.uint8)
    row3[:, :, 1] = np.clip(245.0 - 95.0 * (above + below), 0, 255).astype(np.uint8)
    row3[:, :, 2] = np.clip(245.0 - 115.0 * below, 0, 255).astype(np.uint8)
    row3[fg] = np.array([30, 30, 35], dtype=np.uint8)
    for x in range(w):
        by = int(np.clip(round(features.estimated_baseline_y[x]), 0, h - 1))
        row3[by, x] = np.array([15, 15, 15], dtype=np.uint8)

    sep = np.full((pad, w, 3), 200, dtype=np.uint8)
    canvas = np.concatenate([row0, sep, row1, sep, row2, sep, row3], axis=0)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(canvas, mode="RGB").save(out_path)

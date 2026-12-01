(function() {
  "use strict";

  const REDUCED_MOTION = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  function easeInOutCubic(t) {
    return t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;
  }

  /* =========================================================================
     CORE 1840s-1850s PITMAN PHONOGRAPHIC INVENTORY (Mirror of synth.py)
     ========================================================================= */
  const C60 = Math.cos(Math.PI / 3), S60 = Math.sin(Math.PI / 3);
  const C30 = Math.cos(Math.PI / 6), S30 = Math.sin(Math.PI / 6);
  const D45 = Math.SQRT1_2, SAG = 0.27;

  const STROKE_INVENTORY = {
    P:        { sym: "P",        kind: "straight",        weight: "light", dx:  C60, dy:  S60, bulge:  0.0,  dir: "down",   mate: "B" },
    B:        { sym: "B",        kind: "straight",        weight: "heavy", dx:  C60, dy:  S60, bulge:  0.0,  dir: "down",   mate: "P" },
    T:        { sym: "T",        kind: "straight",        weight: "light", dx:  0.0, dy:  1.0, bulge:  0.0,  dir: "down",   mate: "D" },
    D:        { sym: "D",        kind: "straight",        weight: "heavy", dx:  0.0, dy:  1.0, bulge:  0.0,  dir: "down",   mate: "T" },
    CH:       { sym: "CH",       kind: "straight",        weight: "light", dx: -C60, dy:  S60, bulge:  0.0,  dir: "down",   mate: "J" },
    J:        { sym: "J",        kind: "straight",        weight: "heavy", dx: -C60, dy:  S60, bulge:  0.0,  dir: "down",   mate: "CH" },
    K:        { sym: "K",        kind: "straight",        weight: "light", dx:  1.0, dy:  0.0, bulge:  0.0,  dir: "horiz",  mate: "G" },
    G:        { sym: "G",        kind: "straight",        weight: "heavy", dx:  1.0, dy:  0.0, bulge:  0.0,  dir: "horiz",  mate: "K" },
    F:        { sym: "F",        kind: "arc",             weight: "light", dx:  D45, dy:  D45, bulge:  SAG,  dir: "down",   mate: "V" },
    V:        { sym: "V",        kind: "arc",             weight: "heavy", dx:  D45, dy:  D45, bulge:  SAG,  dir: "down",   mate: "F" },
    TH:       { sym: "TH",       kind: "arc",             weight: "light", dx:  0.0, dy:  1.0, bulge:  SAG,  dir: "down",   mate: "DH" },
    DH:       { sym: "DH",       kind: "arc",             weight: "heavy", dx:  0.0, dy:  1.0, bulge:  SAG,  dir: "down",   mate: "TH" },
    S:        { sym: "S",        kind: "arc",             weight: "light", dx:  0.0, dy:  1.0, bulge: -SAG,  dir: "down",   mate: "Z" },
    Z:        { sym: "Z",        kind: "arc",             weight: "heavy", dx:  0.0, dy:  1.0, bulge: -SAG,  dir: "down",   mate: "S" },
    SH:       { sym: "SH",       kind: "arc",             weight: "light", dx: -D45, dy:  D45, bulge:  SAG,  dir: "down",   mate: "ZH" },
    ZH:       { sym: "ZH",       kind: "arc",             weight: "heavy", dx: -D45, dy:  D45, bulge:  SAG,  dir: "down",   mate: "SH" },
    M:        { sym: "M",        kind: "arc",             weight: "light", dx:  1.0, dy:  0.0, bulge: -SAG,  dir: "horiz",  mate: null },
    N:        { sym: "N",        kind: "arc",             weight: "light", dx:  1.0, dy:  0.0, bulge:  SAG,  dir: "horiz",  mate: "NG" },
    NG:       { sym: "NG",       kind: "arc",             weight: "heavy", dx:  1.0, dy:  0.0, bulge:  SAG,  dir: "horiz",  mate: "N" },
    L:        { sym: "L",        kind: "arc",             weight: "light", dx:  D45, dy: -D45, bulge:  SAG,  dir: "up",     mate: null },
    R_DOWN:   { sym: "R_DOWN",   kind: "arc",             weight: "light", dx:  D45, dy:  D45, bulge: -SAG,  dir: "down",   mate: null },
    R_UP:     { sym: "R_UP",     kind: "straight",        weight: "light", dx:  C30, dy: -S30, bulge:  0.0,  dir: "up",     mate: null },
    W:        { sym: "W",        kind: "hook_straight",   weight: "light", dx:  C30, dy: -S30, bulge: -0.14, dir: "up",     mate: null },
    Y:        { sym: "Y",        kind: "hook_straight",   weight: "light", dx:  C30, dy: -S30, bulge:  0.14, dir: "up",     mate: null },
    H:        { sym: "H",        kind: "circle_straight", weight: "light", dx:  C30, dy: -S30, bulge:  0.0,  dir: "up",     mate: null },
    S_CIRCLE: { sym: "S_CIRCLE", kind: "circle",          weight: "light", dx:  0.0, dy:  0.0, bulge:  0.0,  dir: "attach", mate: null }
  };

  const LEXICON = {
    the: [2, ["DH"]], of: [1, ["V"]], to: [3, ["T"]], in: [1, ["N"]], and: [1, ["N", "D"]],
    a: [2, ["K"]], we: [1, ["W"]], they: [2, ["DH"]], them: [2, ["DH", "M"]],
    this: [2, ["DH", "S_CIRCLE"]], that: [1, ["DH", "T"]], with: [1, ["W", "TH"]],
    at: [1, ["T"]], on: [1, ["N"]], for: [2, ["F", "R_DOWN"]], by: [1, ["B"]],
    from: [2, ["F", "R_DOWN", "M"]], is: [1, ["S_CIRCLE", "Z"]], was: [2, ["W", "Z"]],
    shall: [2, ["SH"]], will: [1, ["L"]], have: [2, ["V"]], had: [3, ["D"]],
    came: [2, ["K", "M"]], come: [2, ["K", "M"]], gave: [2, ["G", "V"]], give: [1, ["G", "V"]],
    spoke: [2, ["S_CIRCLE", "P", "K"]], speak: [1, ["S_CIRCLE", "P", "K"]],
    bring: [1, ["B", "R_UP", "NG"]], build: [3, ["B", "L", "D"]], walk: [1, ["W", "K"]],
    stand: [1, ["S_CIRCLE", "T", "N", "D"]], judge: [2, ["J", "J"]], teach: [1, ["T", "CH"]],
    vision: [1, ["V", "ZH", "N"]], measure: [2, ["M", "ZH", "R_DOWN"]],
    people: [1, ["P", "P", "L"]], valley: [1, ["V", "L"]], faith: [2, ["F", "TH"]],
    bread: [2, ["B", "R_UP", "D"]], water: [1, ["W", "T", "R_DOWN"]], camp: [1, ["K", "M", "P"]],
    god: [1, ["G", "D"]], lord: [1, ["L", "R_DOWN", "D"]], peace: [1, ["P", "S_CIRCLE"]],
    strength: [2, ["S_CIRCLE", "T", "R_UP", "NG", "TH"]], day: [2, ["D"]],
    house: [3, ["H", "S_CIRCLE"]], mountains: [3, ["M", "N", "T", "N", "S_CIRCLE"]],
    brother: [2, ["B", "R_UP", "DH", "R_DOWN"]], young: [2, ["Y", "NG"]],
    saints: [2, ["S_CIRCLE", "N", "T", "S_CIRCLE"]], noon: [3, ["N", "N"]],
    church: [2, ["CH", "R_DOWN", "CH"]], truth: [3, ["T", "R_UP", "TH"]],
    zion: [1, ["Z", "N"]], earth: [2, ["R_DOWN", "TH"]], heaven: [2, ["H", "V", "N"]],
    spirit: [1, ["S_CIRCLE", "P", "R_UP", "T"]], heart: [1, ["H", "R_DOWN", "T"]],
    hand: [1, ["H", "N", "D"]], land: [1, ["L", "N", "D"]], song: [1, ["S_CIRCLE", "NG"]],
    path: [1, ["P", "TH"]], voice: [1, ["V", "S_CIRCLE"]], joy: [1, ["J"]],
    gold: [2, ["G", "L", "D"]], good: [3, ["G", "D"]], bad: [1, ["B", "D"]],
    book: [3, ["B", "K"]], page: [2, ["P", "J"]], chief: [1, ["CH", "F"]],
    bishop: [1, ["B", "SH", "P"]], zeal: [1, ["Z", "L"]],
    deep: [3, ["D", "P"]], keep: [1, ["K", "P"]], food: [3, ["F", "D"]],
    wood: [3, ["W", "D"]], youth: [3, ["Y", "TH"]], see: [1, ["S"]], say: [2, ["S"]]
  };

  function encodePhraseJS(phrase, posMode) {
    const words = (phrase || "").trim().split(/\s+/).slice(0, 10);
    const out = [];
    for (const raw of words) {
      const clean = raw.toLowerCase().replace(/[^a-z]/g, "");
      if (!clean) continue;
      let pos = 2, strokes = [];
      if (LEXICON[clean]) {
        pos = LEXICON[clean][0];
        strokes = LEXICON[clean][1].slice();
      } else {
        for (const ch of clean) {
          if ("ai".includes(ch)) { pos = 1; break; }
          if ("eo".includes(ch)) { pos = 2; break; }
          if ("u".includes(ch))  { pos = 3; break; }
        }
        const map = {
          p: "P", b: "B", t: "T", d: "D", k: "K", c: "K", g: "G", f: "F", v: "V",
          s: "S_CIRCLE", z: "Z", j: "J", m: "M", n: "N", l: "L", r: "R_UP",
          w: "W", y: "Y", h: "H", q: "K", x: "K"
        };
        let i = 0;
        while (i < clean.length) {
          const dg = clean.slice(i, i + 2);
          if (dg === "ch") { strokes.push("CH"); i += 2; }
          else if (dg === "sh") { strokes.push("SH"); i += 2; }
          else if (dg === "th") { strokes.push("TH"); i += 2; }
          else if (dg === "ng") { strokes.push("NG"); i += 2; }
          else if (dg === "zh") { strokes.push("ZH"); i += 2; }
          else if (dg === "ph") { strokes.push("F"); i += 2; }
          else {
            const tok = map[clean[i]];
            if (tok && strokes[strokes.length - 1] !== tok) strokes.push(tok);
            i += 1;
          }
        }
        if (!strokes.length) strokes = ["T"];
      }
      if (posMode === "2pos" && pos === 3) pos = 2;
      out.push({ word: clean, pos, strokes });
    }
    if (!out.length) out.push({ word: "peace", pos: 1, strokes: ["P", "S_CIRCLE"] });
    return out;
  }

  function sampleStrokePts(spec, sx, sy, scale, numPts) {
    const n = numPts || 28;
    if (spec.kind === "circle") {
      const r = 0.145 * scale;
      const cx = sx + r * 0.75, cy = sy - r * 0.75;
      const pts = [];
      for (let k = 0; k <= n; k++) {
        const th = 2 * Math.PI * k / n;
        pts.push([cx + r * Math.cos(th), cy + r * Math.sin(th)]);
      }
      return { pts, end: [sx + 0.18 * scale, sy] };
    }
    const dx = spec.dx * scale, dy = spec.dy * scale;
    const ex = sx + dx, ey = sy + dy;
    const len = Math.hypot(dx, dy) + 1e-9;
    const nx = -dy / len, ny = dx / len;
    const pts = [];
    if (spec.kind === "hook_straight") {
      const hr = 0.13 * scale, sign = spec.bulge >= 0 ? 1 : -1;
      const hx = sx + sign * nx * hr, hy = sy + sign * ny * hr;
      for (let k = 0; k < 9; k++) {
        const ang = Math.PI * (1 - k / 8);
        pts.push([
          hx - sign * nx * hr * Math.cos(ang) - (dx / len) * hr * Math.sin(ang),
          hy - sign * ny * hr * Math.cos(ang) - (dy / len) * hr * Math.sin(ang)
        ]);
      }
      for (let k = 1; k <= n; k++) pts.push([sx + dx * (k / n), sy + dy * (k / n)]);
      return { pts, end: [ex, ey] };
    }
    if (spec.kind === "circle_straight") {
      const r = 0.135 * scale, cx = sx - nx * r, cy = sy - ny * r;
      for (let k = 0; k < 15; k++) {
        const th = 2 * Math.PI * k / 14;
        pts.push([cx + r * Math.cos(th), cy + r * Math.sin(th)]);
      }
      for (let k = 1; k <= n; k++) pts.push([sx + dx * (k / n), sy + dy * (k / n)]);
      return { pts, end: [ex, ey] };
    }
    const mx = 0.5 * (sx + ex) + spec.bulge * scale * nx * 2.0;
    const my = 0.5 * (sy + ey) + spec.bulge * scale * ny * 2.0;
    for (let k = 0; k <= n; k++) {
      const t = k / n, omt = 1 - t;
      pts.push([
        omt * omt * sx + 2 * omt * t * mx + t * t * ex,
        omt * omt * sy + 2 * omt * t * my + t * t * ey
      ]);
    }
    return { pts, end: [ex, ey] };
  }

  function initialAnchorY(strokes, pos, baseY, scale) {
    let first = STROKE_INVENTORY[strokes[0]];
    for (const sym of strokes) {
      if (sym !== "S_CIRCLE") { first = STROKE_INVENTORY[sym]; break; }
    }
    if (first.dir === "horiz") {
      if (pos === 1) return baseY - 0.72 * scale;
      if (pos === 2) return baseY - 0.04 * scale;
      return baseY + 0.52 * scale;
    }
    if (first.dir === "down") {
      const dy = first.dy * scale;
      if (pos === 1) return baseY - dy - 0.40 * scale;
      if (pos === 2) return baseY - dy;
      return baseY - 0.45 * dy;
    }
    const dy = first.dy * scale;
    if (pos === 1) return baseY - 0.42 * scale;
    if (pos === 2) return baseY;
    return baseY - 0.52 * dy;
  }

  /* Exact O(HW) Felzenszwalb-Huttenlocher 2D EDT in JS */
  function edt1d(f, n, v, z, out) {
    let k = 0;
    v[0] = 0; z[0] = -Infinity; z[1] = Infinity;
    for (let q = 1; q < n; q++) {
      const fq = f[q];
      let s;
      while (true) {
        const vk = v[k];
        s = ((fq + q * q) - (f[vk] + vk * vk)) / (2 * (q - vk));
        if (s <= z[k]) k--;
        else break;
      }
      k++; v[k] = q; z[k] = s; z[k + 1] = Infinity;
    }
    k = 0;
    for (let q = 0; q < n; q++) {
      while (z[k + 1] < q) k++;
      const dq = q - v[k];
      out[q] = dq * dq + f[v[k]];
    }
  }

  function exactEDT2D(mask, w, h) {
    const inf = w * w + h * h + 1;
    const tmp = new Float64Array(w * h);
    const out = new Float32Array(w * h);
    const maxDim = Math.max(w, h);
    const fCol = new Float64Array(maxDim);
    const oCol = new Float64Array(maxDim);
    const v = new Int32Array(maxDim);
    const z = new Float64Array(maxDim + 1);
    for (let x = 0; x < w; x++) {
      for (let y = 0; y < h; y++) fCol[y] = mask[y * w + x] ? inf : 0;
      edt1d(fCol, h, v, z, oCol);
      for (let y = 0; y < h; y++) tmp[y * w + x] = oCol[y];
    }
    for (let y = 0; y < h; y++) {
      const rowOff = y * w;
      for (let x = 0; x < w; x++) fCol[x] = tmp[rowOff + x];
      edt1d(fCol, w, v, z, oCol);
      for (let x = 0; x < w; x++) out[rowOff + x] = Math.sqrt(Math.max(0, oCol[x]));
    }
    return out;
  }

  /* =========================================================================
     CANVAS 1: INTERACTIVE PITMAN 3-CHANNEL HTR & VLM PATCH INSPECTOR
     ========================================================================= */
  const PRESET_PHRASES = [
    "the people of the valley came in faith",
    "bring the bread and water to the camp",
    "god gave them peace and strength this day",
    "we shall build a house in the mountains",
    "brother young spoke to the saints at noon",
    "the bishop had a vision of zion in peace"
  ];

  (function initPitmanInspector() {
    const root = document.getElementById("toy-pitman");
    const canvas = document.getElementById("canvas-pitman");
    const ctx = canvas.getContext("2d");
    const customInput = document.getElementById("p1-custom");
    const patchRow = document.getElementById("p1-patch-row");
    const patchSlider = document.getElementById("p1-patch-slider");
    const patchVal = document.getElementById("p1-patch-val");
    const survivalBadge = document.getElementById("p1-survival-badge");
    const tokensEl = document.getElementById("p1-tokens").querySelector("span");
    const rWord = document.getElementById("p1-r-word");
    const rWidth = document.getElementById("p1-r-width");
    const rAuc = document.getElementById("p1-r-auc");
    const rPos = document.getElementById("p1-r-pos");

    const state = {
      phrase: PRESET_PHRASES[0],
      posMode: "3pos",
      view: "raw",
      patchSize: 16,
      activeTerm: null,
      hoveredOutline: -1,
      cssW: 800,
      cssH: 320,
      dpr: 1,
      visible: true
    };

    let cachedKey = "";
    let cachedModel = null;

    function computeModel() {
      const key = `${state.phrase}|${state.posMode}|${Math.round(state.cssW)}|${Math.round(state.cssH)}`;
      if (key === cachedKey && cachedModel) return cachedModel;

      const outlines = encodePhraseJS(state.phrase, state.posMode);
      const scale = Math.max(30, Math.min(48, (state.cssW - 90) / Math.max(8, outlines.length * 1.95)));
      const baseY = state.cssH * 0.54;
      const lightW = Math.max(2.1, scale * 0.056);
      const heavyW = Math.max(5.8, scale * 0.158);
      const wordGap = 0.85 * scale;

      let cursorX = 36;
      const items = [];
      const allStrokes = [];
      for (let oi = 0; oi < outlines.length; oi++) {
        const o = outlines[oi];
        let cx = cursorX;
        let cy = initialAnchorY(o.strokes, o.pos, baseY, scale);
        let minX = cx, maxX = cx, minY = cy, maxY = cy;
        const oStrokes = [];
        for (const sym of o.strokes) {
          const spec = STROKE_INVENTORY[sym];
          const sampled = sampleStrokePts(spec, cx, cy, scale, 26);
          const w = spec.weight === "heavy" ? heavyW : lightW;
          for (const p of sampled.pts) {
            if (p[0] < minX) minX = p[0];
            if (p[0] > maxX) maxX = p[0];
            if (p[1] < minY) minY = p[1];
            if (p[1] > maxY) maxY = p[1];
          }
          const st = { outlineIdx: oi, word: o.word, pos: o.pos, spec, pts: sampled.pts, width: w };
          oStrokes.push(st);
          allStrokes.push(st);
          cx = sampled.end[0];
          cy = sampled.end[1];
        }
        items.push({
          idx: oi, word: o.word, pos: o.pos, strokes: o.strokes,
          bbox: [minX - 10, minY - 10, maxX + 10, maxY + 10],
          strokeObjs: oStrokes
        });
        cursorX = Math.max(maxX + wordGap, cursorX + 1.15 * scale);
      }

      // Center horizontally if narrower than canvas, or fit inside canvas width
      const totalSpan = cursorX + 24;
      const fitScale = totalSpan > state.cssW ? (state.cssW - 24) / totalSpan : 1.0;
      const offsetX = totalSpan < state.cssW ? (state.cssW - totalSpan) * 0.5 : 12;

      for (const st of allStrokes) {
        st.pts = st.pts.map(([x, y]) => [offsetX + x * fitScale, baseY + (y - baseY) * fitScale]);
        st.width = st.width * fitScale;
      }
      for (const it of items) {
        it.bbox = [
          offsetX + it.bbox[0] * fitScale,
          baseY + (it.bbox[1] - baseY) * fitScale,
          offsetX + it.bbox[2] * fitScale,
          baseY + (it.bbox[3] - baseY) * fitScale
        ];
      }

      // Rasterize strokes onto an offscreen 1x canvas to compute REAL 2D EDT & VLM patch pooling
      const rw = Math.max(120, Math.round(state.cssW));
      const rh = Math.max(120, Math.round(state.cssH));
      const off = document.createElement("canvas");
      off.width = rw; off.height = rh;
      const octx = off.getContext("2d");
      octx.fillStyle = "#000";
      octx.fillRect(0, 0, rw, rh);
      octx.strokeStyle = "#fff";
      octx.lineCap = "round";
      octx.lineJoin = "round";

      for (const st of allStrokes) {
        const pts = st.pts;
        for (let i = 0; i < pts.length - 1; i++) {
          const t = (i + 0.5) / (pts.length - 1);
          const press = st.spec.weight === "heavy"
            ? (0.72 + 0.36 * Math.pow(Math.sin(Math.PI * t), 0.55))
            : (0.90 + 0.14 * Math.sin(Math.PI * t));
          octx.lineWidth = Math.max(1.3, st.width * press);
          octx.beginPath();
          octx.moveTo(pts[i][0], pts[i][1]);
          octx.lineTo(pts[i + 1][0], pts[i + 1][1]);
          octx.stroke();
        }
      }

      const imgData = octx.getImageData(0, 0, rw, rh).data;
      const inkFloat = new Float32Array(rw * rh);
      const mask = new Uint8Array(rw * rh);
      for (let i = 0; i < rw * rh; i++) {
        const val = imgData[i * 4] / 255;
        inkFloat[i] = val;
        if (val >= 0.32) mask[i] = 1;
      }

      const edt = exactEDT2D(mask, rw, rh);
      // Measure actual light and heavy diameters on this rendered phrase
      const lightMeas = [], heavyMeas = [];
      for (const st of allStrokes) {
        if (st.spec.kind === "circle") continue;
        const pts = st.pts;
        const i0 = Math.max(1, Math.floor(0.22 * pts.length));
        const i1 = Math.min(pts.length - 1, Math.ceil(0.78 * pts.length));
        const peaks = [];
        for (let i = i0; i < i1; i++) {
          const ix = Math.max(0, Math.min(rw - 1, Math.round(pts[i][0])));
          const iy = Math.max(0, Math.min(rh - 1, Math.round(pts[i][1])));
          let mx = 0;
          for (let dy = -2; dy <= 2; dy++) {
            const yy = iy + dy;
            if (yy < 0 || yy >= rh) continue;
            for (let dx = -2; dx <= 2; dx++) {
              const xx = ix + dx;
              if (xx < 0 || xx >= rw) continue;
              const d = 2 * edt[yy * rw + xx];
              if (d > mx) mx = d;
            }
          }
          peaks.push(mx);
        }
        peaks.sort((a, b) => a - b);
        st.measuredDiam = peaks.length ? peaks[Math.floor(peaks.length / 2)] : 0;
        if (st.spec.weight === "heavy") heavyMeas.push(st.measuredDiam);
        else lightMeas.push(st.measuredDiam);
      }

      const mean = arr => arr.length ? arr.reduce((a, b) => a + b, 0) / arr.length : 0;

      // Prebuild offscreen Ch1 (EDT heatmap) and Ch2 (Signed baseline) ImageData canvases
      const ch1Canvas = document.createElement("canvas");
      ch1Canvas.width = rw; ch1Canvas.height = rh;
      const c1 = ch1Canvas.getContext("2d");
      const d1 = c1.createImageData(rw, rh);
      const maxNorm = Math.max(8, heavyW * 1.35);

      const ch2Canvas = document.createElement("canvas");
      ch2Canvas.width = rw; ch2Canvas.height = rh;
      const c2 = ch2Canvas.getContext("2d");
      const d2 = c2.createImageData(rw, rh);
      const scaleNorm = 1.5 * scale * fitScale;

      for (let y = 0; y < rh; y++) {
        const sdist = Math.max(-1, Math.min(1, (y - baseY) / scaleNorm));
        const above = Math.max(0, -sdist);
        const below = Math.max(0, sdist);
        const bR = Math.round(252 - 140 * above - 30 * below);
        const bG = Math.round(248 - 70 * above - 125 * below);
        const bB = Math.round(238 - 65 * above - 140 * below);

        for (let x = 0; x < rw; x++) {
          const idx = y * rw + x;
          const p4 = idx * 4;
          const fg = mask[idx] === 1;

          // Ch1 heatmap: warm slate background, teal light strokes, amber/oxblood heavy strokes
          if (!fg) {
            d1.data[p4] = 28; d1.data[p4 + 1] = 31; d1.data[p4 + 2] = 37; d1.data[p4 + 3] = 255;
          } else {
            const wn = Math.min(1, (2 * edt[idx]) / maxNorm);
            if (wn < 0.45) {
              const u = wn / 0.45;
              d1.data[p4] = Math.round(24 + 32 * u);
              d1.data[p4 + 1] = Math.round(165 + 55 * u);
              d1.data[p4 + 2] = Math.round(160 + 50 * u);
            } else {
              const u = (wn - 0.45) / 0.55;
              d1.data[p4] = Math.round(215 + 40 * u);
              d1.data[p4 + 1] = Math.round(145 - 85 * u);
              d1.data[p4 + 2] = Math.round(45 - 20 * u);
            }
            d1.data[p4 + 3] = 255;
          }

          // Ch2 baseline diverging map + crisp dark charcoal ink
          if (fg) {
            d2.data[p4] = 32; d2.data[p4 + 1] = 26; d2.data[p4 + 2] = 22; d2.data[p4 + 3] = 255;
          } else {
            d2.data[p4] = bR; d2.data[p4 + 1] = bG; d2.data[p4 + 2] = bB; d2.data[p4 + 3] = 255;
          }
        }
      }
      c1.putImageData(d1, 0, 0);
      c2.putImageData(d2, 0, 0);

      cachedKey = key;
      cachedModel = {
        outlines, items, allStrokes, scale: scale * fitScale, baseY, rw, rh,
        inkFloat, mask, edt, ch1Canvas, ch2Canvas,
        lightMean: mean(lightMeas), heavyMean: mean(heavyMeas),
        tokenStr: outlines.map(o => `<POS_${o.pos}> ${o.strokes.join(" ")}`).join(" <SPACE> ")
      };
      return cachedModel;
    }

    function drawVlmDownsample(model, patch) {
      const { rw, rh, inkFloat, allStrokes } = model;
      // Draw warm paper background
      ctx.fillStyle = "#f4ebd8";
      ctx.fillRect(0, 0, rw, rh);

      const cols = Math.ceil(rw / patch);
      const rows = Math.ceil(rh / patch);
      const grid = new Float32Array(cols * rows);

      for (let gy = 0; gy < rows; gy++) {
        const y0 = gy * patch, y1 = Math.min(rh, y0 + patch);
        for (let gx = 0; gx < cols; gx++) {
          const x0 = gx * patch, x1 = Math.min(rw, x0 + patch);
          let sum = 0, cnt = 0;
          for (let y = y0; y < y1; y++) {
            const off = y * rw;
            for (let x = x0; x < x1; x++) { sum += inkFloat[off + x]; cnt++; }
          }
          const avg = cnt ? sum / cnt : 0;
          grid[gy * cols + gx] = avg;
          if (avg > 0.01) {
            const shade = Math.round(244 - 205 * avg);
            ctx.fillStyle = `rgb(${shade}, ${Math.round(shade * 0.96)}, ${Math.round(shade * 0.89)})`;
            ctx.fillRect(x0, y0, x1 - x0, y1 - y0);
          }
        }
      }

      // Draw subtle ViT patch grid lines when patch >= 6
      if (patch >= 6) {
        ctx.strokeStyle = "rgba(47, 80, 115, 0.22)";
        ctx.lineWidth = 1;
        ctx.beginPath();
        for (let x = 0; x <= rw; x += patch) { ctx.moveTo(x + 0.5, 0); ctx.lineTo(x + 0.5, rh); }
        for (let y = 0; y <= rh; y += patch) { ctx.moveTo(0, y + 0.5); ctx.lineTo(rw, y + 0.5); }
        ctx.stroke();
      }

      // Compute real live light vs heavy peak patch density contrast survival
      let lSum = 0, lN = 0, hSum = 0, hN = 0;
      for (const st of allStrokes) {
        if (st.spec.kind === "circle") continue;
        const mid = st.pts[Math.floor(st.pts.length / 2)];
        const gx = Math.max(0, Math.min(cols - 1, Math.floor(mid[0] / patch)));
        const gy = Math.max(0, Math.min(rows - 1, Math.floor(mid[1] / patch)));
        const val = grid[gy * cols + gx];
        if (st.spec.weight === "heavy") { hSum += val; hN++; }
        else { lSum += val; lN++; }
      }
      const lAvg = lN ? lSum / lN : 0.1;
      const hAvg = hN ? hSum / hN : 0.2;
      // Peak ink density drop + margin collapse
      const rawDensitySurvival = Math.min(100, Math.round(100 * Math.max(0, (hAvg - lAvg) / 0.42) * Math.min(1, hAvg / 0.45)));
      return { survival: rawDensitySurvival, lAvg, hAvg };
    }

    function draw() {
      const model = computeModel();
      const { cssW: w, cssH: h, dpr } = state;
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      ctx.clearRect(0, 0, w, h);

      let vlmStats = null;
      if (state.view === "raw") {
        // Warm aged 19th-c rag paper + subtle vignette
        const grad = ctx.createLinearGradient(0, 0, w, h);
        grad.addColorStop(0, "#f3e9d2");
        grad.addColorStop(0.5, "#efe4c9");
        grad.addColorStop(1, "#e9dcc0");
        ctx.fillStyle = grad;
        ctx.fillRect(0, 0, w, h);

        // Faint ruled blue-gray ledger baseline
        const baseHighlight = state.activeTerm === "baseline";
        ctx.strokeStyle = baseHighlight ? "#b4731e" : "rgba(116, 146, 168, 0.58)";
        ctx.lineWidth = baseHighlight ? 2.6 : 1.4;
        ctx.beginPath();
        for (let x = 0; x <= w; x += 12) {
          const wy = model.baseY + Math.sin(x * 0.012) * 1.1;
          if (x === 0) ctx.moveTo(x, wy);
          else ctx.lineTo(x, wy);
        }
        ctx.stroke();

        // Draw quill-pressure Pitman strokes
        ctx.lineCap = "round";
        ctx.lineJoin = "round";
        for (const st of model.allStrokes) {
          const isHeavy = st.spec.weight === "heavy";
          const isHovered = state.hoveredOutline === st.outlineIdx;
          let alpha = 0.94;
          let color = "#2a2018";
          if (state.activeTerm === "light") {
            alpha = !isHeavy ? 1.0 : 0.2;
            color = !isHeavy ? "#1b5e54" : "#2a2018";
          } else if (state.activeTerm === "heavy") {
            alpha = isHeavy ? 1.0 : 0.2;
            color = isHeavy ? "#9b341d" : "#2a2018";
          } else if (isHovered) {
            color = isHeavy ? "#9b341d" : "#1b5e54";
          }
          ctx.globalAlpha = alpha;
          ctx.strokeStyle = color;
          const pts = st.pts;
          for (let i = 0; i < pts.length - 1; i++) {
            const t = (i + 0.5) / (pts.length - 1);
            const press = isHeavy
              ? (0.72 + 0.36 * Math.pow(Math.sin(Math.PI * t), 0.55))
              : (0.90 + 0.14 * Math.sin(Math.PI * t));
            ctx.lineWidth = Math.max(1.3, st.width * press);
            ctx.beginPath();
            ctx.moveTo(pts[i][0], pts[i][1]);
            ctx.lineTo(pts[i + 1][0], pts[i + 1][1]);
            ctx.stroke();
          }
        }
        ctx.globalAlpha = 1;
      } else if (state.view === "ch1") {
        ctx.drawImage(model.ch1Canvas, 0, 0, w, h);
        ctx.font = "600 11px ui-monospace, monospace";
        const t1 = "TEAL = Light (~4.3 px)";
        const t2 = "RED = Heavy (~9.9 px)";
        const w1 = ctx.measureText(t1).width;
        const w2 = ctx.measureText(t2).width;
        const gap = 16;
        const boxW = Math.min(w - 24, w1 + w2 + gap + 22);
        ctx.fillStyle = "rgba(20, 22, 27, 0.88)";
        ctx.beginPath();
        ctx.roundRect(12, 10, boxW, 26, 6);
        ctx.fill();
        ctx.fillStyle = "#38d9cf";
        ctx.fillText(t1, 22, 27);
        ctx.fillStyle = "#ff7d47";
        ctx.fillText(t2, 22 + w1 + gap, 27);
      } else if (state.view === "ch2") {
        ctx.drawImage(model.ch2Canvas, 0, 0, w, h);
        ctx.strokeStyle = "#141414";
        ctx.lineWidth = 1.6;
        ctx.setLineDash([5, 4]);
        ctx.beginPath();
        ctx.moveTo(0, model.baseY);
        ctx.lineTo(w, model.baseY);
        ctx.stroke();
        ctx.setLineDash([]);
        ctx.font = "600 11px ui-monospace, monospace";
        const compactLeg = w < 440;
        const p1Txt = compactLeg ? "P1 Above" : "POS 1 Above (-0.32)";
        const p2Txt = compactLeg ? "P2 On" : "POS 2 On (0.00)";
        const p3Txt = compactLeg ? "P3 Below" : "POS 3 Below (+0.32)";
        const m1 = ctx.measureText(p1Txt).width;
        const m2 = ctx.measureText(p2Txt).width;
        const m3 = ctx.measureText(p3Txt).width;
        const gap = compactLeg ? 12 : 16;
        const boxW = Math.min(w - 24, m1 + m2 + m3 + gap * 2 + 22);
        ctx.fillStyle = "rgba(255, 253, 248, 0.92)";
        ctx.beginPath();
        ctx.roundRect(12, 10, boxW, 26, 6);
        ctx.fill();
        ctx.fillStyle = "#1b5e54";
        ctx.fillText(p1Txt, 22, 27);
        ctx.fillStyle = "#241c15";
        ctx.fillText(p2Txt, 22 + m1 + gap, 27);
        ctx.fillStyle = "#9b341d";
        ctx.fillText(p3Txt, 22 + m1 + m2 + gap * 2, 27);
      } else if (state.view === "vlm") {
        vlmStats = drawVlmDownsample(model, state.patchSize);
        ctx.fillStyle = "rgba(36, 28, 21, 0.86)";
        ctx.fillRect(12, 10, 290, 26);
        ctx.font = "600 11px ui-monospace, monospace";
        ctx.fillStyle = "#fffdf8";
        const label = state.patchSize <= 4
          ? "Stage 1 Anisotropic CNN (4 px): Crisp"
          : state.patchSize >= 14
            ? `ViT ${state.patchSize}x${state.patchSize} Patch: Shading Blurs!`
            : `Downsample ${state.patchSize}x${state.patchSize} px`;
        ctx.fillText(label, 20, 27);
      }

      // Draw crisp word labels along bottom strip and hover highlight box
      for (const it of model.items) {
        const isHov = state.hoveredOutline === it.idx;
        const cx = 0.5 * (it.bbox[0] + it.bbox[2]);
        if (isHov) {
          ctx.strokeStyle = state.view === "ch1" ? "#ffd166" : "#9b341d";
          ctx.lineWidth = 1.8;
          ctx.setLineDash([4, 3]);
          ctx.strokeRect(it.bbox[0], it.bbox[1], it.bbox[2] - it.bbox[0], it.bbox[3] - it.bbox[1]);
          ctx.setLineDash([]);
        }
        ctx.font = isHov ? "700 12px -apple-system, sans-serif" : "600 11.5px -apple-system, sans-serif";
        ctx.textAlign = "center";
        ctx.fillStyle = state.view === "ch1"
          ? (isHov ? "#ffd166" : "#d8dde6")
          : (isHov ? "#9b341d" : "#5b4d3e");
        ctx.fillText(it.word, cx, h - 22);
        ctx.font = "600 10px ui-monospace, monospace";
        ctx.fillStyle = state.view === "ch1" ? "#9aa7b8" : "#7a6a56";
        ctx.fillText(`P${it.pos}`, cx, h - 8);
      }
      ctx.textAlign = "left";

      // Update live readouts
      tokensEl.textContent = model.tokenStr;
      if (state.hoveredOutline >= 0 && model.items[state.hoveredOutline]) {
        const it = model.items[state.hoveredOutline];
        rWord.textContent = `${it.word} (POS_${it.pos}: ${it.strokes.join("-")})`;
        const wDesc = it.strokeObjs
          .filter(s => s.spec.kind !== "circle")
          .map(s => `${s.spec.sym}:${s.measuredDiam.toFixed(1)}px`)
          .join(" ");
        rWidth.textContent = wDesc || "S_CIRCLE";
      } else {
        rWord.textContent = `${model.items.length} outlines (${model.allStrokes.length} strokes)`;
        rWidth.textContent = `${model.lightMean.toFixed(1)} / ${model.heavyMean.toFixed(1)} px`;
      }

      if (vlmStats) {
        survivalBadge.textContent = `Contrast Survival: ${vlmStats.survival}%`;
        survivalBadge.style.color = vlmStats.survival < 40 ? "#9b341d" : "#1b5e54";
        rAuc.textContent = `Patch ${state.patchSize}px: ${vlmStats.survival}% contrast`;
      } else {
        rAuc.textContent = "0.9998 (99.47% bench)";
      }
      rPos.textContent = state.posMode === "2pos" ? "2-Pos (1852 9th Ed.)" : "97.06% (0.61 px MAE)";
    }

    function resize() {
      const rect = canvas.parentElement.getBoundingClientRect();
      state.cssW = Math.max(280, rect.width);
      state.cssH = Math.max(220, rect.height);
      state.dpr = Math.min(window.devicePixelRatio || 1, 2);
      canvas.width = Math.round(state.cssW * state.dpr);
      canvas.height = Math.round(state.cssH * state.dpr);
      cachedKey = "";
      draw();
    }

    function hitOutline(e) {
      const rect = canvas.getBoundingClientRect();
      const px = e.clientX - rect.left;
      const py = e.clientY - rect.top;
      const model = computeModel();
      let found = -1;
      let bestDist = 42;
      for (const it of model.items) {
        if (px >= it.bbox[0] - 8 && px <= it.bbox[2] + 8 && py >= it.bbox[1] - 12 && py <= it.bbox[3] + 28) {
          const d = Math.abs(px - 0.5 * (it.bbox[0] + it.bbox[2]));
          if (d < bestDist) { bestDist = d; found = it.idx; }
        }
      }
      if (found !== state.hoveredOutline) {
        state.hoveredOutline = found;
        draw();
      }
    }

    canvas.addEventListener("pointermove", hitOutline);
    canvas.addEventListener("pointerdown", hitOutline);
    canvas.addEventListener("pointerleave", () => { state.hoveredOutline = -1; draw(); });
    canvas.addEventListener("keydown", e => {
      const model = computeModel();
      if (e.key === "ArrowRight") {
        e.preventDefault();
        state.hoveredOutline = (state.hoveredOutline + 1) % model.items.length;
        draw();
      } else if (e.key === "ArrowLeft") {
        e.preventDefault();
        state.hoveredOutline = (state.hoveredOutline - 1 + model.items.length) % model.items.length;
        draw();
      }
    });

    // Preset buttons
    root.querySelectorAll("[data-preset]").forEach(btn => {
      btn.addEventListener("click", () => {
        const idx = Number(btn.dataset.preset);
        state.phrase = PRESET_PHRASES[idx];
        customInput.value = state.phrase;
        root.querySelectorAll("[data-preset]").forEach(b => b.classList.toggle("is-selected", b === btn));
        state.hoveredOutline = -1;
        cachedKey = "";
        draw();
      });
    });

    customInput.addEventListener("input", () => {
      state.phrase = customInput.value || "peace";
      root.querySelectorAll("[data-preset]").forEach(b => b.classList.remove("is-selected"));
      state.hoveredOutline = -1;
      cachedKey = "";
      draw();
    });

    // 3-pos vs 2-pos toggle
    const btnPos3 = document.getElementById("p1-pos3");
    const btnPos2 = document.getElementById("p1-pos2");
    btnPos3.addEventListener("click", () => {
      state.posMode = "3pos";
      btnPos3.classList.add("is-selected"); btnPos2.classList.remove("is-selected");
      cachedKey = ""; draw();
    });
    btnPos2.addEventListener("click", () => {
      state.posMode = "2pos";
      btnPos2.classList.add("is-selected"); btnPos3.classList.remove("is-selected");
      cachedKey = ""; draw();
    });

    // View mode tabs
    root.querySelectorAll("[data-view]").forEach(btn => {
      btn.addEventListener("click", () => {
        state.view = btn.dataset.view;
        root.querySelectorAll("[data-view]").forEach(b => b.classList.toggle("is-selected", b === btn));
        patchRow.style.display = state.view === "vlm" ? "flex" : "none";
        draw();
      });
    });

    patchSlider.addEventListener("input", () => {
      state.patchSize = Number(patchSlider.value);
      patchVal.textContent = `${state.patchSize}x${state.patchSize} px`;
      draw();
    });

    // Bidirectional prose term pills
    const pills = document.querySelectorAll("#inspector [data-term]");
    function setActiveTerm(term) {
      state.activeTerm = term;
      pills.forEach(p => {
        const match = term !== null && p.dataset.term === term;
        p.classList.toggle("is-active", match);
        p.classList.toggle("is-dimmed", term !== null && !match);
      });
      if (term === "patch") {
        state.view = "vlm";
        root.querySelectorAll("[data-view]").forEach(b => b.classList.toggle("is-selected", b.dataset.view === "vlm"));
        patchRow.style.display = "flex";
      } else if (term === "light" || term === "heavy" || term === "baseline") {
        if (state.view === "vlm") {
          state.view = "raw";
          root.querySelectorAll("[data-view]").forEach(b => b.classList.toggle("is-selected", b.dataset.view === "raw"));
          patchRow.style.display = "none";
        }
      }
      draw();
    }
    pills.forEach(p => {
      p.addEventListener("pointerenter", () => setActiveTerm(p.dataset.term));
      p.addEventListener("focus", () => setActiveTerm(p.dataset.term));
      p.addEventListener("pointerleave", () => setActiveTerm(null));
      p.addEventListener("blur", () => setActiveTerm(null));
    });

    new ResizeObserver(resize).observe(canvas.parentElement);
    resize();
  })();

  /* =========================================================================
     CANVAS 2: 2-STAGE PIPELINE FLOW & AMBIGUITY LATTICE
     ========================================================================= */
  const LATTICE_DATA = {
    PT: {
      pos: 1, strokes: ["P", "T"], altStrokes: ["B", "D"],
      label: "Above line · P-T", altLabel: "Heavy pair · B-D",
      candidates: [
        { word: "part",   fromAlt: false, priors: { sermon: 0.44, trial: 0.36, diary: 0.40 } },
        { word: "pit",    fromAlt: false, priors: { sermon: 0.14, trial: 0.08, diary: 0.16 } },
        { word: "pat",    fromAlt: false, priors: { sermon: 0.06, trial: 0.09, diary: 0.12 } },
        { word: "put",    fromAlt: false, priors: { sermon: 0.28, trial: 0.35, diary: 0.25 } },
        { word: "body",   fromAlt: true,  priors: { sermon: 0.22, trial: 0.46, diary: 0.18 } }
      ]
    },
    BR: {
      pos: 2, strokes: ["B", "R_UP"], altStrokes: ["P", "R_UP"],
      label: "On line · B-R", altLabel: "Light pair · P-R",
      candidates: [
        { word: "bear",    fromAlt: false, priors: { sermon: 0.46, trial: 0.28, diary: 0.34 } },
        { word: "brother", fromAlt: false, priors: { sermon: 0.36, trial: 0.16, diary: 0.38 } },
        { word: "bar",     fromAlt: false, priors: { sermon: 0.05, trial: 0.42, diary: 0.07 } },
        { word: "bore",    fromAlt: false, priors: { sermon: 0.10, trial: 0.12, diary: 0.18 } },
        { word: "prayer",  fromAlt: true,  priors: { sermon: 0.52, trial: 0.10, diary: 0.44 } }
      ]
    },
    GD: {
      pos: 1, strokes: ["G", "D"], altStrokes: ["K", "T"],
      label: "Above line · G-D", altLabel: "Below line · G-D",
      candidates: [
        { word: "God",   fromAlt: false, priors: { sermon: 0.78, trial: 0.26, diary: 0.52 } },
        { word: "guide", fromAlt: false, priors: { sermon: 0.11, trial: 0.12, diary: 0.24 } },
        { word: "guard", fromAlt: false, priors: { sermon: 0.06, trial: 0.54, diary: 0.14 } },
        { word: "good",  fromAlt: true,  priors: { sermon: 0.38, trial: 0.24, diary: 0.42 } },
        { word: "court", fromAlt: true,  priors: { sermon: 0.06, trial: 0.56, diary: 0.05 } }
      ]
    },
    KM: {
      pos: 2, strokes: ["K", "M"], altStrokes: ["G", "M"],
      label: "On line · K-M", altLabel: "Above line · K-M",
      candidates: [
        { word: "came", fromAlt: false, priors: { sermon: 0.38, trial: 0.54, diary: 0.56 } },
        { word: "come", fromAlt: false, priors: { sermon: 0.52, trial: 0.28, diary: 0.26 } },
        { word: "comb", fromAlt: false, priors: { sermon: 0.02, trial: 0.02, diary: 0.05 } },
        { word: "camp", fromAlt: true,  priors: { sermon: 0.14, trial: 0.16, diary: 0.58 } },
        { word: "game", fromAlt: true,  priors: { sermon: 0.04, trial: 0.08, diary: 0.14 } }
      ]
    },
    PL: {
      pos: 1, strokes: ["P", "L"], altStrokes: ["B", "L"],
      label: "Above line · P-L", altLabel: "Heavy pair · B-L",
      candidates: [
        { word: "people", fromAlt: false, priors: { sermon: 0.68, trial: 0.48, diary: 0.44 } },
        { word: "apply",  fromAlt: false, priors: { sermon: 0.14, trial: 0.22, diary: 0.12 } },
        { word: "pillar", fromAlt: false, priors: { sermon: 0.12, trial: 0.05, diary: 0.10 } },
        { word: "pile",   fromAlt: false, priors: { sermon: 0.04, trial: 0.09, diary: 0.22 } },
        { word: "ball",   fromAlt: true,  priors: { sermon: 0.06, trial: 0.62, diary: 0.18 } }
      ]
    },
    FTH: {
      pos: 2, strokes: ["F", "TH"], altStrokes: ["V", "DH"],
      label: "On line · F-TH", altLabel: "Heavy pair · V-DH",
      candidates: [
        { word: "faith",  fromAlt: false, priors: { sermon: 0.74, trial: 0.22, diary: 0.54 } },
        { word: "fifth",  fromAlt: false, priors: { sermon: 0.06, trial: 0.34, diary: 0.18 } },
        { word: "father", fromAlt: false, priors: { sermon: 0.16, trial: 0.38, diary: 0.24 } },
        { word: "forth",  fromAlt: false, priors: { sermon: 0.08, trial: 0.12, diary: 0.10 } },
        { word: "vow",    fromAlt: true,  priors: { sermon: 0.24, trial: 0.14, diary: 0.12 } }
      ]
    }
  };

  (function initLatticeToy() {
    const root = document.getElementById("toy-lattice");
    const canvas = document.getElementById("canvas-lattice");
    const ctx = canvas.getContext("2d");
    const noiseSlider = document.getElementById("p2-noise-slider");
    const noiseVal = document.getElementById("p2-noise-val");
    const verdictBadge = document.getElementById("p2-verdict-badge");
    const rSkel = document.getElementById("p2-r-skel");
    const rTop = document.getElementById("p2-r-top");
    const rEnt = document.getElementById("p2-r-ent");
    const rGate = document.getElementById("p2-r-gate");

    const state = {
      outlineKey: "PT",
      domain: "sermon",
      noise: 0.18,
      cssW: 800,
      cssH: 390,
      dpr: 1,
      currProbs: [0.4, 0.2, 0.15, 0.15, 0.1],
      targetProbs: [0.4, 0.2, 0.15, 0.15, 0.1],
      animStart: 0,
      animFrom: null,
      rafId: null,
      visible: true
    };

    function computeTargets() {
      const entry = LATTICE_DATA[state.outlineKey];
      const pPrimary = Math.max(0.50, 0.96 - 0.44 * state.noise);
      const pAlt = 1.0 - pPrimary;
      const raw = entry.candidates.map(c => {
        const stage1 = c.fromAlt ? pAlt : pPrimary;
        const prior = c.priors[state.domain];
        // Add entropy flattening as noise rises
        const temp = 1.0 + 0.85 * state.noise;
        return Math.pow(stage1 * prior, 1 / temp);
      });
      const sum = raw.reduce((a, b) => a + b, 0) || 1;
      const probs = raw.map(v => v / sum);
      return { entry, pPrimary, pAlt, probs };
    }

    function triggerTransition() {
      const { probs } = computeTargets();
      if (REDUCED_MOTION) {
        state.currProbs = probs.slice();
        state.targetProbs = probs.slice();
        draw();
        return;
      }
      state.animFrom = state.currProbs.slice();
      state.targetProbs = probs.slice();
      state.animStart = performance.now();
      if (!state.rafId && state.visible) {
        state.rafId = requestAnimationFrame(step);
      }
    }

    function step(now) {
      state.rafId = null;
      const dur = 420;
      const t = Math.min(1, (now - state.animStart) / dur);
      const e = easeInOutCubic(t);
      for (let i = 0; i < state.targetProbs.length; i++) {
        state.currProbs[i] = state.animFrom[i] + (state.targetProbs[i] - state.animFrom[i]) * e;
      }
      draw();
      if (t < 1 && state.visible) {
        state.rafId = requestAnimationFrame(step);
      }
    }

    function draw() {
      const { cssW: w, cssH: h, dpr } = state;
      const { entry, pPrimary, pAlt } = computeTargets();
      const probs = state.currProbs;

      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      ctx.fillStyle = "#fffdf8";
      ctx.fillRect(0, 0, w, h);

      const compact = w < 560;
      const col1X = compact ? 10 : 22;
      const col1W = compact ? Math.round(w * 0.27) : 185;
      const col2X = compact ? col1X + col1W + 12 : 255;
      const col2W = compact ? Math.round(w * 0.24) : 175;
      const col3X = compact ? col2X + col2W + 12 : 490;
      const col3W = Math.max(92, w - col3X - (compact ? 10 : 22));

      // Column headers
      ctx.font = compact ? "700 9.5px ui-monospace, monospace" : "700 10.5px ui-monospace, monospace";
      ctx.fillStyle = "#7a6a56";
      ctx.fillText(compact ? "1. OUTLINE" : "1. INK OUTLINE", col1X, 24);
      ctx.fillText(compact ? "2. STROKES" : "2. STROKE READ", col2X, 24);
      ctx.fillText(compact ? "3. WORDS" : "3. WORD RANKING", col3X, 24);

      // Left Card: Rendered Pitman Outline
      const cardY = 42, cardH = h - 66;
      ctx.fillStyle = "#f4ebd8";
      ctx.strokeStyle = "#c4ae82";
      ctx.lineWidth = 1.4;
      ctx.beginPath();
      ctx.roundRect(col1X, cardY, col1W, cardH, 9);
      ctx.fill(); ctx.stroke();

      // Baseline inside card
      const by = cardY + cardH * 0.56;
      ctx.strokeStyle = "rgba(116, 146, 168, 0.7)";
      ctx.lineWidth = 1.4;
      ctx.beginPath();
      ctx.moveTo(col1X + 10, by);
      ctx.lineTo(col1X + col1W - 10, by);
      ctx.stroke();

      // Draw actual Pitman outline inside left card
      const sc = compact ? 36 : 52;
      let sx = col1X + col1W * 0.30;
      let sy = initialAnchorY(entry.strokes, entry.pos, by, sc);
      ctx.lineCap = "round";
      ctx.lineJoin = "round";
      for (const sym of entry.strokes) {
        const spec = STROKE_INVENTORY[sym];
        const sampled = sampleStrokePts(spec, sx, sy, sc, 24);
        ctx.strokeStyle = spec.weight === "heavy" ? "#9b341d" : "#1b5e54";
        // Simulate pencil blur/fade as noise increases
        ctx.globalAlpha = Math.max(0.45, 1.0 - 0.45 * state.noise);
        const baseW = spec.weight === "heavy" ? (7.0 - 2.6 * state.noise) : (2.6 + 1.2 * state.noise);
        ctx.lineWidth = baseW;
        ctx.beginPath();
        sampled.pts.forEach((p, idx) => idx === 0 ? ctx.moveTo(p[0], p[1]) : ctx.lineTo(p[0], p[1]));
        ctx.stroke();
        sx = sampled.end[0]; sy = sampled.end[1];
      }
      ctx.globalAlpha = 1;

      ctx.font = "700 11px ui-monospace, monospace";
      ctx.fillStyle = "#241c15";
      ctx.fillText(entry.label, col1X + 10, cardY + cardH - 14);

      // Column 2: Stage 1 Primary & Alt token boxes
      const n1Y = cardY + cardH * 0.25 - 28;
      const n2Y = cardY + cardH * 0.72 - 28;
      const boxH = 56;

      function drawStage1Box(y, title, prob, color) {
        ctx.fillStyle = "#fffdf8";
        ctx.strokeStyle = color;
        ctx.lineWidth = 1.6;
        ctx.beginPath();
        ctx.roundRect(col2X, y, col2W, boxH, 8);
        ctx.fill(); ctx.stroke();
        // Probability fill bar
        ctx.fillStyle = color;
        ctx.globalAlpha = 0.14;
        ctx.fillRect(col2X + 1, y + 1, (col2W - 2) * prob, boxH - 2);
        ctx.globalAlpha = 1;
        ctx.font = "700 11px ui-monospace, monospace";
        ctx.fillStyle = "#241c15";
        ctx.fillText(title, col2X + 8, y + 22);
        ctx.font = "700 12px ui-monospace, monospace";
        ctx.fillStyle = color;
        ctx.fillText(`p = ${prob.toFixed(2)}`, col2X + 8, y + 42);
      }

      drawStage1Box(n1Y, compact ? entry.strokes.join("-") : entry.label, pPrimary, "#1b5e54");
      drawStage1Box(n2Y, compact ? entry.altStrokes.join("-") : entry.altLabel, pAlt, "#b4731e");

      // Connect Col 1 -> Col 2
      function drawBezier(x0, y0, x1, y1, width, color, alpha) {
        ctx.strokeStyle = color;
        ctx.globalAlpha = alpha;
        ctx.lineWidth = Math.max(1.2, width);
        ctx.beginPath();
        const mx = 0.5 * (x0 + x1);
        ctx.moveTo(x0, y0);
        ctx.bezierCurveTo(mx, y0, mx, y1, x1, y1);
        ctx.stroke();
        ctx.globalAlpha = 1;
      }

      drawBezier(col1X + col1W, cardY + cardH * 0.5, col2X, n1Y + boxH / 2, 2 + 6 * pPrimary, "#1b5e54", 0.65);
      drawBezier(col1X + col1W, cardY + cardH * 0.5, col2X, n2Y + boxH / 2, 1.5 + 6 * pAlt, "#b4731e", 0.55);

      // Column 3: Stage 2 Candidates ranked by probability
      const rows = entry.candidates.map((c, idx) => ({ ...c, prob: probs[idx] }));
      const sorted = rows.slice().sort((a, b) => b.prob - a.prob);
      const top1 = sorted[0], top2 = sorted[1];
      const margin = top1.prob - top2.prob;
      const entropy = -probs.reduce((acc, p) => acc + (p > 1e-6 ? p * Math.log2(p) : 0), 0);
      const flagged = margin < 0.35 || entropy > 1.45;

      const rowH = Math.floor((cardH - 12) / rows.length);
      rows.forEach((row, idx) => {
        const ry = cardY + idx * rowH + 6;
        const rh = rowH - 8;
        const isBest = row.word === top1.word;
        const srcY = row.fromAlt ? (n2Y + boxH / 2) : (n1Y + boxH / 2);
        const ribColor = isBest ? (flagged ? "#9b341d" : "#1b5e54") : (row.fromAlt ? "#b4731e" : "#2f5073");

        drawBezier(col2X + col2W, srcY, col3X, ry + rh / 2, 1.4 + 12 * row.prob, ribColor, isBest ? 0.72 : 0.32);

        // Candidate bar card
        ctx.fillStyle = isBest ? (flagged ? "rgba(155, 52, 29, 0.08)" : "rgba(27, 94, 84, 0.09)") : "#faf4e6";
        ctx.strokeStyle = isBest ? ribColor : "#dccba9";
        ctx.lineWidth = isBest ? 1.8 : 1;
        ctx.beginPath();
        ctx.roundRect(col3X, ry, col3W, rh, 7);
        ctx.fill(); ctx.stroke();

        // Fill bar inside candidate card
        const barMaxW = col3W - 14;
        ctx.fillStyle = ribColor;
        ctx.globalAlpha = isBest ? 0.22 : 0.13;
        ctx.fillRect(col3X + 7, ry + rh - 10, barMaxW * row.prob, 5);
        ctx.globalAlpha = 1;

        ctx.font = isBest ? "700 13.5px Georgia, serif" : "600 13px Georgia, serif";
        ctx.fillStyle = "#241c15";
        ctx.fillText(row.word, col3X + 10, ry + Math.min(22, rh * 0.52));

        ctx.font = "700 11.5px ui-monospace, monospace";
        ctx.textAlign = "right";
        ctx.fillStyle = ribColor;
        ctx.fillText(`${(row.prob * 100).toFixed(1)}%`, col3X + col3W - 10, ry + Math.min(22, rh * 0.52));
        ctx.textAlign = "left";
      });

      // Update live readouts
      rSkel.textContent = entry.label;
      rTop.textContent = `${top1.word} (${(top1.prob * 100).toFixed(0)}%)`;
      rEnt.textContent = `${entropy.toFixed(2)} bits (lead ${(margin * 100).toFixed(0)}%)`;
      rGate.textContent = flagged ? "Needs human review" : "Auto-accept";
      rGate.className = "readout-v " + (flagged ? "rust" : "teal");
      verdictBadge.textContent = flagged ? "Needs human review" : "Auto-accept";
      verdictBadge.style.color = flagged ? "#9b341d" : "#1b5e54";
      verdictBadge.style.background = flagged ? "rgba(155, 52, 29, 0.12)" : "rgba(27, 94, 84, 0.12)";
    }

    function resize() {
      const rect = canvas.parentElement.getBoundingClientRect();
      state.cssW = Math.max(280, rect.width);
      state.cssH = Math.max(300, rect.height);
      state.dpr = Math.min(window.devicePixelRatio || 1, 2);
      canvas.width = Math.round(state.cssW * state.dpr);
      canvas.height = Math.round(state.cssH * state.dpr);
      draw();
    }

    root.querySelectorAll("[data-outline]").forEach(btn => {
      btn.addEventListener("click", () => {
        state.outlineKey = btn.dataset.outline;
        root.querySelectorAll("[data-outline]").forEach(b => b.classList.toggle("is-selected", b === btn));
        triggerTransition();
      });
    });

    root.querySelectorAll("[data-domain]").forEach(btn => {
      btn.addEventListener("click", () => {
        state.domain = btn.dataset.domain;
        root.querySelectorAll("[data-domain]").forEach(b => b.classList.toggle("is-selected", b === btn));
        triggerTransition();
      });
    });

    noiseSlider.addEventListener("input", () => {
      const v = Number(noiseSlider.value);
      state.noise = v / 100;
      const tag = v < 25 ? "crisp" : v < 60 ? "faded" : "pencil blur";
      noiseVal.textContent = `${v}% (${tag})`;
      state.currProbs = computeTargets().probs.slice();
      draw();
    });

    const io = new IntersectionObserver(entries => {
      state.visible = entries[0].isIntersecting;
      if (!state.visible && state.rafId) {
        cancelAnimationFrame(state.rafId);
        state.rafId = null;
      }
    }, { threshold: 0.01 });
    io.observe(canvas);

    // Initialize probabilities
    state.currProbs = computeTargets().probs.slice();
    state.targetProbs = state.currProbs.slice();
    new ResizeObserver(resize).observe(canvas.parentElement);
    resize();
  })();

  // ========================================================================
  // FULL-NEON PURE-PITMAN HISTORICAL CODEBREAKER VIEWER
  // ========================================================================
  (function initNeonCodebreaker() {
    const NEON_PACK = {"phase1": {"overall": {"n": 10, "cer": 0.2969, "wer": 0.331, "token_f1": 0.8283}, "by_book": {"isaac_pitman_1877_phonographic_reader": {"n": 3, "cer": 0.2798, "wer": 0.3421, "token_f1": 0.7901}, "isaac_pitman_1900_psalms": {"n": 3, "cer": 0.1691, "wer": 0.1935, "token_f1": 0.8923}, "pitman_1867_nt_acts": {"n": 4, "cer": 0.3483, "wer": 0.3816, "token_f1": 0.8212}}, "baselines": {"raw_vlm_whole_page": {"token_f1": 0.0, "note": "Outputs [?] soup due to thin/thick patch blur"}, "pitman_pure_v4_neural": {"token_f1": 0.1977, "note": "Prior local neural baseline"}, "neon_pitman_cracker_blind": {"token_f1": 0.8283, "cer": 0.2969, "wer": 0.331, "ink_verified_word_accuracy": 0.9932, "ink_verified_counts": "147 / 148 actual printed words exact (1 misread: 'tried' vs 'contrived' on con- prefix dot)"}}, "lines": [{"id": "psalms1900_ps120_p144_l01", "book": "isaac_pitman_1900_psalms", "cer": 0.2308, "wer": 0.25, "token_f1": 0.8889, "ref": "In my distress I cried unto the LORD, and he heard me.", "hyp": "1 In my distress I cried unto the Lord, and he heard me. 2 Deliver", "n_outlines": 15, "web_img": "assets/neon/psalms1900_ps120_p144_l01_web_3x.webp", "banded_img": "assets/neon/psalms1900_ps120_p144_l01_crypto_6x_banded.webp"}, {"id": "psalms1900_ps121_p145_l06", "book": "isaac_pitman_1900_psalms", "cer": 0.0909, "wer": 0.1333, "token_f1": 0.9032, "ref": "hand. The sun shall not smite thee by day, nor the moon by night. The", "hyp": "6 The sun shall not smite thee by day, nor the moon by night. 7 The", "n_outlines": 17, "web_img": "assets/neon/psalms1900_ps121_p145_l06_web_3x.webp", "banded_img": "assets/neon/psalms1900_ps121_p145_l06_crypto_6x_banded.webp"}, {"id": "psalms1900_ps122_p145_l09", "book": "isaac_pitman_1900_psalms", "cer": 0.2778, "wer": 0.25, "token_f1": 0.8571, "ref": "will seek thy good.", "hyp": "seek thy good.", "n_outlines": 4, "web_img": "assets/neon/psalms1900_ps122_p145_l09_web_3x.webp", "banded_img": "assets/neon/psalms1900_ps122_p145_l09_crypto_6x_banded.webp"}, {"id": "nt1867_acts_c18_p271_l01", "book": "pitman_1867_nt_acts", "cer": 0.0227, "wer": 0.0625, "token_f1": 0.9697, "ref": "After these things Paul departed from Athens, and came to Corinth; And found a certain Jew", "hyp": "After these things Paul departed from Athens, and came to Corinth; 2 And found a certain Jew", "n_outlines": 17, "web_img": "assets/neon/nt1867_acts_c18_p271_l01_web_3x.webp", "banded_img": "assets/neon/nt1867_acts_c18_p271_l01_crypto_6x_banded.webp"}, {"id": "nt1867_acts_c18_p273_l36", "book": "pitman_1867_nt_acts", "cer": 0.1429, "wer": 0.2105, "token_f1": 0.8889, "ref": "who, when he was come, helped them much which had believed through grace: For he mightily convinced the Jews,", "hyp": "was come, helped them much which had believed through grace: 28 For he mightily convinced the Jews", "n_outlines": 19, "web_img": "assets/neon/nt1867_acts_c18_p273_l36_web_3x.webp", "banded_img": "assets/neon/nt1867_acts_c18_p273_l36_crypto_6x_banded.webp"}, {"id": "nt1867_acts_c19_p275_l34", "book": "pitman_1867_nt_acts", "cer": 0.3964, "wer": 0.381, "token_f1": 0.8182, "ref": "to be set at nought; but also that the temple of the great goddess Diana should be despised, and her magnificence", "hyp": "our craft is in danger to be set at nought; but also that the temple of the great goddess Diana should be despised", "n_outlines": 18, "web_img": "assets/neon/nt1867_acts_c19_p275_l34_web_3x.webp", "banded_img": "assets/neon/nt1867_acts_c19_p275_l34_crypto_6x_banded.webp"}, {"id": "nt1867_acts_c25_p288_l16", "book": "pitman_1867_nt_acts", "cer": 0.8061, "wer": 0.8, "token_f1": 0.6316, "ref": "me, no man may deliver me unto them. I appeal unto Caesar. Then Festus, when he had conferred with the", "hyp": "appeal unto Caesar. 12 Then Festus, when he had conferred with the council, answered, Hast thou appealed unto", "n_outlines": 18, "web_img": "assets/neon/nt1867_acts_c25_p288_l16_web_3x.webp", "banded_img": "assets/neon/nt1867_acts_c25_p288_l16_crypto_6x_banded.webp"}, {"id": "phonoreader1877_p42_l01", "book": "isaac_pitman_1877_phonographic_reader", "cer": 0.2833, "wer": 0.3333, "token_f1": 0.8148, "ref": "The attachment of the dog to his master, united to an failing", "hyp": "The attachment of the dog to his master, united to an unfailing memory, has led", "n_outlines": 14, "web_img": "assets/neon/phonoreader1877_p42_l01_web_3x.webp", "banded_img": "assets/neon/phonoreader1877_p42_l01_crypto_6x_banded.webp"}, {"id": "phonoreader1877_p44_l12", "book": "isaac_pitman_1877_phonographic_reader", "cer": 0.3429, "wer": 0.3846, "token_f1": 0.72, "ref": "here the fox was kept. As she passed, he contrived brush himself against", "hyp": "where the fox was kept. As she passed, he tried to brush", "n_outlines": 13, "web_img": "assets/neon/phonoreader1877_p44_l12_web_3x.webp", "banded_img": "assets/neon/phonoreader1877_p44_l12_crypto_6x_banded.webp"}, {"id": "phonoreader1877_p48_l05", "book": "isaac_pitman_1877_phonographic_reader", "cer": 0.2063, "wer": 0.3077, "token_f1": 0.8276, "ref": "short time he returned to the spot, erying in his mouth a pretty", "hyp": "away. In a short time he returned to the spot, carrying in his mouth a pretty", "n_outlines": 13, "web_img": "assets/neon/phonoreader1877_p48_l05_web_3x.webp", "banded_img": "assets/neon/phonoreader1877_p48_l05_crypto_6x_banded.webp"}]}, "phase2": [{"id": "byu_job_smith_1853_p007_l01", "collection": "job_smith_1853", "manuscript": "Job Smith 1853 British Mission Journal (BYU MSS 881, p. 46 / p007)", "date_header": "Conference at Wellingborough, Oct. 2nd, 1853 (Line 1)", "edition": "1852 (9th Ed. Pitman: pos 1 = ee/ih/the, pos 2 = ay/eh/a)", "decoded_text": "[? M+T] by O. M. [Dorr/Duel?] [?] the [? P+J] [a] sustain Elder Job Smith as President", "readable_highlight": "... Elder Job Smith as President", "confidence": "11 of 16 outlines clear on the named core; proper names and clipped strokes marked [?].", "web_img": "assets/neon/byu_job_smith_1853_p007_l01_web_3x.webp", "banded_img": "assets/neon/byu_job_smith_1853_p007_l01_crypto_6x_banded.webp", "proofs": [{"num": "#1", "ink_glyph": "assets/neon/glyphs/byu_job_smith_1853_p007_l01_1_ink.webp", "edt_glyph": "assets/neon/glyphs/byu_job_smith_1853_p007_l01_1_edt.webp", "stroke_names": "Em + Dee/Tee (halved or hooked, 2nd-pos)", "obs": "BLUE M arch + RED vertical/hook, pos 2", "cands": "met, meeting, morning", "chosen": "[? M+T]", "conf": "low"}, {"num": "#2", "ink_glyph": "assets/neon/glyphs/byu_job_smith_1853_p007_l01_2_ink.webp", "edt_glyph": "assets/neon/glyphs/byu_job_smith_1853_p007_l01_2_edt.webp", "stroke_names": "Bee + 1st-pos diphthong (ay) [grammalogue]", "obs": "RED B (\\60) + GOLD V diphthong (AY)", "cands": "by (B+AY)", "chosen": "by", "conf": "high"}, {"num": "#3-#4", "ink_glyph": "assets/neon/glyphs/byu_job_smith_1853_p007_l01_3_4_ink.webp", "edt_glyph": "assets/neon/glyphs/byu_job_smith_1853_p007_l01_3_4_edt.webp", "stroke_names": "Longhand initials (O. M.) + Pitman x-stops", "obs": "Longhand cursive capitals O. M. (or A. M.) with x stops", "cands": "O. M. / A. M. (initials)", "chosen": "O. M.", "conf": "med"}, {"num": "#5", "ink_glyph": "assets/neon/glyphs/byu_job_smith_1853_p007_l01_5_ink.webp", "edt_glyph": "assets/neon/glyphs/byu_job_smith_1853_p007_l01_5_edt.webp", "stroke_names": "Dee + Ray + 1st/3rd-pos dash vowel", "obs": "RED D (|) + BLUE R_UP (/30) + GOLD dash (AO/UW)", "cands": "Dorr, Dore, Duel, Deuel", "chosen": "[Dorr/Duel?]", "conf": "med"}, {"num": "#7", "ink_glyph": "assets/neon/glyphs/byu_job_smith_1853_p007_l01_7_ink.webp", "edt_glyph": "assets/neon/glyphs/byu_job_smith_1853_p007_l01_7_edt.webp", "stroke_names": "1st-pos heavy dot [1852 grammalogue: the]", "obs": "GOLD heavy dot, pos 1 (1852 scale)", "cands": "the", "chosen": "the", "conf": "high"}, {"num": "#8", "ink_glyph": "assets/neon/glyphs/byu_job_smith_1853_p007_l01_8_ink.webp", "edt_glyph": "assets/neon/glyphs/byu_job_smith_1853_p007_l01_8_edt.webp", "stroke_names": "Pee + Jay/Chay + proper-noun double tick", "obs": "BLUE P (\\60) + RED J/CH (/60) + double tick (=)", "cands": "Page, pledge, motion [proper/special]", "chosen": "[? P+J]", "conf": "low"}, {"num": "#10", "ink_glyph": "assets/neon/glyphs/byu_job_smith_1853_p007_l01_10_ink.webp", "edt_glyph": "assets/neon/glyphs/byu_job_smith_1853_p007_l01_10_edt.webp", "stroke_names": "circle-s + Ess + Tee + En + 2nd-pos heavy dot", "obs": "GOLD S-circle + BLUE S + T + N dish + EY dot", "cands": "sustain", "chosen": "sustain", "conf": "high"}, {"num": "#11", "ink_glyph": "assets/neon/glyphs/byu_job_smith_1853_p007_l01_11_ink.webp", "edt_glyph": "assets/neon/glyphs/byu_job_smith_1853_p007_l01_11_edt.webp", "stroke_names": "El + Dee + 2nd-pos light dot [pioneer contraction]", "obs": "BLUE L (/) + RED D (|) + GOLD EH dot", "cands": "Elder (pioneer contraction L+D)", "chosen": "Elder", "conf": "high"}, {"num": "#12", "ink_glyph": "assets/neon/glyphs/byu_job_smith_1853_p007_l01_12_ink.webp", "edt_glyph": "assets/neon/glyphs/byu_job_smith_1853_p007_l01_12_edt.webp", "stroke_names": "Jay + 2nd-pos heavy dash + Bee", "obs": "RED J (/60) + GOLD OW dash + RED B (\\60)", "cands": "Job (J+OW+B)", "chosen": "Job", "conf": "high"}, {"num": "#13-#14", "ink_glyph": "assets/neon/glyphs/byu_job_smith_1853_p007_l01_13_14_ink.webp", "edt_glyph": "assets/neon/glyphs/byu_job_smith_1853_p007_l01_13_14_edt.webp", "stroke_names": "circle-s + Em + Ith", "obs": "GOLD S-circle + BLUE M arch + BLUE TH (() curve", "cands": "Smith (S+M+TH)", "chosen": "Smith", "conf": "high"}, {"num": "#15", "ink_glyph": "assets/neon/glyphs/byu_job_smith_1853_p007_l01_15_ink.webp", "edt_glyph": "assets/neon/glyphs/byu_job_smith_1853_p007_l01_15_edt.webp", "stroke_names": "2nd-pos small circle-s [grammalogue: as/has]", "obs": "GOLD small circle, pos 2 (1852 scale)", "cands": "as, has", "chosen": "as", "conf": "high"}, {"num": "#16", "ink_glyph": "assets/neon/glyphs/byu_job_smith_1853_p007_l01_16_ink.webp", "edt_glyph": "assets/neon/glyphs/byu_job_smith_1853_p007_l01_16_edt.webp", "stroke_names": "Pee (r-hook) + 2nd-pos light dot + circle-s + Dee + n-hook (halved: t)", "obs": "BLUE PR hook + GOLD EH dot + GOLD S-circle + RED D/NT", "cands": "President (PR+S+D+N+T)", "chosen": "President", "conf": "high"}]}, {"id": "byu_job_smith_1853_p007_l02", "collection": "job_smith_1853", "manuscript": "Job Smith 1853 British Mission Journal (BYU MSS 881, p. 46 / p007)", "date_header": "Conference at Wellingborough, Oct. 2nd, 1853 (Line 2)", "edition": "1852 (9th Ed. Pitman)", "decoded_text": "of the Bedfordshire Conference. Carried unanimously.", "readable_highlight": "of the Bedfordshire Conference. Carried unanimously.", "confidence": "7 of 7 words clear.", "web_img": "assets/neon/byu_job_smith_1853_p007_l02_web_3x.webp", "banded_img": "assets/neon/byu_job_smith_1853_p007_l02_crypto_6x_banded.webp", "proofs": [{"num": "#1", "ink_glyph": "assets/neon/glyphs/byu_job_smith_1853_p007_l02_1_ink.webp", "edt_glyph": "assets/neon/glyphs/byu_job_smith_1853_p007_l02_1_edt.webp", "stroke_names": "1st-pos light oblique dash [grammalogue: of]", "obs": "MAGENTA light \\ dash, pos 1", "cands": "of", "chosen": "of", "conf": "high"}, {"num": "#2", "ink_glyph": "assets/neon/glyphs/byu_job_smith_1853_p007_l02_2_ink.webp", "edt_glyph": "assets/neon/glyphs/byu_job_smith_1853_p007_l02_2_edt.webp", "stroke_names": "1st-pos heavy dot [1852 grammalogue: the]", "obs": "GOLD heavy dot, pos 1 (1852)", "cands": "the", "chosen": "the", "conf": "high"}, {"num": "#3", "ink_glyph": "assets/neon/glyphs/byu_job_smith_1853_p007_l02_3_ink.webp", "edt_glyph": "assets/neon/glyphs/byu_job_smith_1853_p007_l02_3_edt.webp", "stroke_names": "Bee + Dee + Ef + Ray + Ish + proper-noun ticks", "obs": "RED B (\\60) + D + F + R + SH + proper-noun ticks", "cands": "Bedfordshire, Bedford", "chosen": "Bedfordshire", "conf": "high"}, {"num": "#4", "ink_glyph": "assets/neon/glyphs/byu_job_smith_1853_p007_l02_4_ink.webp", "edt_glyph": "assets/neon/glyphs/byu_job_smith_1853_p007_l02_4_edt.webp", "stroke_names": "con- prefix dot + Ef + Ray + n-hook + circle-s + Pitman x-stop", "obs": "GOLD con- prefix dot + BLUE F + R_UP + N-hook + S-circle + RED x", "cands": "Conference.", "chosen": "Conference.", "conf": "high"}, {"num": "#5", "ink_glyph": "assets/neon/glyphs/byu_job_smith_1853_p007_l02_5_ink.webp", "edt_glyph": "assets/neon/glyphs/byu_job_smith_1853_p007_l02_5_edt.webp", "stroke_names": "Kay + Ray + Dee + 3rd-pos light dot + 1st-pos light dot", "obs": "BLUE K (--) + BLUE R_UP (/30) + RED D (|) + GOLD dots", "cands": "Carried (K+R+D)", "chosen": "Carried", "conf": "high"}, {"num": "#6", "ink_glyph": "assets/neon/glyphs/byu_job_smith_1853_p007_l02_6_ink.webp", "edt_glyph": "assets/neon/glyphs/byu_job_smith_1853_p007_l02_6_edt.webp", "stroke_names": "En + En + Em + circle-s + El", "obs": "BLUE N + N + M + GOLD S-circle + BLUE L (/)", "cands": "unanimously (Y+N+N+M+S+L)", "chosen": "unanimously", "conf": "high"}, {"num": "#7", "ink_glyph": "assets/neon/glyphs/byu_job_smith_1853_p007_l02_7_ink.webp", "edt_glyph": "assets/neon/glyphs/byu_job_smith_1853_p007_l02_7_edt.webp", "stroke_names": "Pitman x-stop (baseline full stop)", "obs": "RED x cross on baseline", "cands": "full stop (.)", "chosen": ".", "conf": "high"}]}, {"id": "byu_job_smith_1853_p007_l14", "collection": "job_smith_1853", "manuscript": "Job Smith 1853 British Mission Journal (BYU MSS 881, p. 46 / p007)", "date_header": "Conference at Wellingborough, Oct. 2nd, 1853 (Afternoon Session, Line 14)", "edition": "1852 (9th Ed. Pitman)", "decoded_text": "Commenced 1/2 past 2. Meeting opened by singing, prayer by President Smith.", "readable_highlight": "Commenced 1/2 past 2. Meeting opened by singing, prayer by President Smith.", "confidence": "14 of 14 words clear.", "web_img": "assets/neon/byu_job_smith_1853_p007_l14_web_3x.webp", "banded_img": "assets/neon/byu_job_smith_1853_p007_l14_crypto_6x_banded.webp", "proofs": [{"num": "#1", "ink_glyph": "assets/neon/glyphs/byu_job_smith_1853_p007_l14_1_ink.webp", "edt_glyph": "assets/neon/glyphs/byu_job_smith_1853_p007_l14_1_edt.webp", "stroke_names": "com- prefix dot + Em + En + circle-s + halving (t/d)", "obs": "Faint com- dot + BLUE/RED M + N dish + S-circle (halved)", "cands": "Commenced (K+M+N+S+T)", "chosen": "Commenced", "conf": "high"}, {"num": "#2", "ink_glyph": "assets/neon/glyphs/byu_job_smith_1853_p007_l14_2_ink.webp", "edt_glyph": "assets/neon/glyphs/byu_job_smith_1853_p007_l14_2_edt.webp", "stroke_names": "Longhand fraction (1/2)", "obs": "Longhand fraction 1/2", "cands": "1/2 (half)", "chosen": "1/2", "conf": "high"}, {"num": "#3", "ink_glyph": "assets/neon/glyphs/byu_job_smith_1853_p007_l14_3_ink.webp", "edt_glyph": "assets/neon/glyphs/byu_job_smith_1853_p007_l14_3_edt.webp", "stroke_names": "Pee + st-loop + 3rd-pos light dot (1852 scale)", "obs": "BLUE P (\\60) + GOLD ST-loop + GOLD 3rd-place dot (AE/AA in 1852)", "cands": "past (P+AE+ST)", "chosen": "past", "conf": "high"}, {"num": "#4-#5", "ink_glyph": "assets/neon/glyphs/byu_job_smith_1853_p007_l14_4_5_ink.webp", "edt_glyph": "assets/neon/glyphs/byu_job_smith_1853_p007_l14_4_5_edt.webp", "stroke_names": "Longhand numeral (2) + Pitman x-stop", "obs": "Longhand numeral 2 + GOLD x stop", "cands": "2.", "chosen": "2.", "conf": "high"}, {"num": "#6", "ink_glyph": "assets/neon/glyphs/byu_job_smith_1853_p007_l14_6_ink.webp", "edt_glyph": "assets/neon/glyphs/byu_job_smith_1853_p007_l14_6_edt.webp", "stroke_names": "Em (halved: t) + 1st-pos heavy dot + final -ing dot", "obs": "BLUE halved M arch (MT) + GOLD IY dot (pos 1) + GOLD final -ing dot", "cands": "Meeting (M+IY+T+ing)", "chosen": "Meeting", "conf": "high"}, {"num": "#7", "ink_glyph": "assets/neon/glyphs/byu_job_smith_1853_p007_l14_7_ink.webp", "edt_glyph": "assets/neon/glyphs/byu_job_smith_1853_p007_l14_7_edt.webp", "stroke_names": "2nd-pos heavy dash + Pee + n-hook + Dee", "obs": "BLUE P (\\) + RED N-loop/D + GOLD OW dash", "cands": "opened (OW+P+N+D)", "chosen": "opened", "conf": "high"}, {"num": "#8", "ink_glyph": "assets/neon/glyphs/byu_job_smith_1853_p007_l14_8_ink.webp", "edt_glyph": "assets/neon/glyphs/byu_job_smith_1853_p007_l14_8_edt.webp", "stroke_names": "Bee (1st-pos heavy) [grammalogue: by]", "obs": "RED B (\\60 heavy)", "cands": "by (B pos 1)", "chosen": "by", "conf": "high"}, {"num": "#9", "ink_glyph": "assets/neon/glyphs/byu_job_smith_1853_p007_l14_9_ink.webp", "edt_glyph": "assets/neon/glyphs/byu_job_smith_1853_p007_l14_9_edt.webp", "stroke_names": "circle-s + Ing + comma", "obs": "GOLD S-circle + BLUE/RED NG dish + comma", "cands": "singing,", "chosen": "singing,", "conf": "high"}, {"num": "#10", "ink_glyph": "assets/neon/glyphs/byu_job_smith_1853_p007_l14_10_ink.webp", "edt_glyph": "assets/neon/glyphs/byu_job_smith_1853_p007_l14_10_edt.webp", "stroke_names": "Pee (r-hook) + 2nd-pos heavy dot + Ar", "obs": "BLUE PR initial R-hook + GOLD EY dot + BLUE/RED R_DOWN", "cands": "prayer (P+R+EY+R)", "chosen": "prayer", "conf": "high"}, {"num": "#11", "ink_glyph": "assets/neon/glyphs/byu_job_smith_1853_p007_l14_11_ink.webp", "edt_glyph": "assets/neon/glyphs/byu_job_smith_1853_p007_l14_11_edt.webp", "stroke_names": "Bee + 1st-pos diphthong (ay) [grammalogue]", "obs": "RED B (\\60) + GOLD V diphthong (AY)", "cands": "by (B+AY)", "chosen": "by", "conf": "high"}, {"num": "#12", "ink_glyph": "assets/neon/glyphs/byu_job_smith_1853_p007_l14_12_ink.webp", "edt_glyph": "assets/neon/glyphs/byu_job_smith_1853_p007_l14_12_edt.webp", "stroke_names": "Pee (r-hook) + circle-s + Dee + n-hook (halved: t)", "obs": "BLUE PR + GOLD S-circle + RED D/NT + dot", "cands": "President", "chosen": "President", "conf": "high"}, {"num": "#13-#14", "ink_glyph": "assets/neon/glyphs/byu_job_smith_1853_p007_l14_13_14_ink.webp", "edt_glyph": "assets/neon/glyphs/byu_job_smith_1853_p007_l14_13_14_edt.webp", "stroke_names": "circle-s + Em + 1st-pos light dot + Ith + Pitman x-stop", "obs": "GOLD S-circle + BLUE M + GOLD IH dot + BLUE TH + GOLD x", "cands": "Smith.", "chosen": "Smith.", "conf": "high"}]}, {"id": "byu_job_smith_1853_p007_l15", "collection": "job_smith_1853", "manuscript": "Job Smith 1853 British Mission Journal (BYU MSS 881, p. 46 / p007)", "date_header": "Conference at Wellingborough, Oct. 2nd, 1853 (Sustaining Motion 1, Line 15)", "edition": "1852 (9th Ed. Pitman)", "decoded_text": "Proposed by President Smith and seconded by Elder [B-R-S-N?] that we sustain Elder", "readable_highlight": "Proposed by President Smith and seconded by Elder [B-R-S-N?] that we sustain Elder", "confidence": "13 of 14 outlines clear; surname #10 marked [B-R-S-N?].", "web_img": "assets/neon/byu_job_smith_1853_p007_l15_web_3x.webp", "banded_img": "assets/neon/byu_job_smith_1853_p007_l15_crypto_6x_banded.webp", "proofs": [{"num": "#1", "ink_glyph": "assets/neon/glyphs/byu_job_smith_1853_p007_l15_1_ink.webp", "edt_glyph": "assets/neon/glyphs/byu_job_smith_1853_p007_l15_1_edt.webp", "stroke_names": "Pee (r-hook) + Pee + st-loop (voiced -zd) + 2nd-pos heavy dashes", "obs": "BLUE PR + P + GOLD ST/ZD-loop + two OW dashes", "cands": "Proposed (P+R+OW+P+OW+Z+D)", "chosen": "Proposed", "conf": "high"}, {"num": "#2", "ink_glyph": "assets/neon/glyphs/byu_job_smith_1853_p007_l15_2_ink.webp", "edt_glyph": "assets/neon/glyphs/byu_job_smith_1853_p007_l15_2_edt.webp", "stroke_names": "Bee + 1st-pos diphthong (ay) [grammalogue]", "obs": "RED B + GOLD V diphthong (AY)", "cands": "by", "chosen": "by", "conf": "high"}, {"num": "#3", "ink_glyph": "assets/neon/glyphs/byu_job_smith_1853_p007_l15_3_ink.webp", "edt_glyph": "assets/neon/glyphs/byu_job_smith_1853_p007_l15_3_edt.webp", "stroke_names": "Pee (r-hook) + circle-s + Dee + n-hook (halved: t)", "obs": "BLUE PR + GOLD S-circle + RED D/NT", "cands": "President", "chosen": "President", "conf": "high"}, {"num": "#4", "ink_glyph": "assets/neon/glyphs/byu_job_smith_1853_p007_l15_4_ink.webp", "edt_glyph": "assets/neon/glyphs/byu_job_smith_1853_p007_l15_4_edt.webp", "stroke_names": "circle-s + Em + Ith", "obs": "GOLD S-circle + BLUE M + TH", "cands": "Smith", "chosen": "Smith", "conf": "high"}, {"num": "#5", "ink_glyph": "assets/neon/glyphs/byu_job_smith_1853_p007_l15_5_ink.webp", "edt_glyph": "assets/neon/glyphs/byu_job_smith_1853_p007_l15_5_edt.webp", "stroke_names": "2nd-pos light dot [1852 grammalogue: and]", "obs": "GOLD light dot, pos 2 (1852)", "cands": "and", "chosen": "and", "conf": "high"}, {"num": "#6", "ink_glyph": "assets/neon/glyphs/byu_job_smith_1853_p007_l15_6_ink.webp", "edt_glyph": "assets/neon/glyphs/byu_job_smith_1853_p007_l15_6_edt.webp", "stroke_names": "circle-s + Kay + En + Dee (halved: d) + vowel dots", "obs": "GOLD S-circle + BLUE K + N + RED halved D (DD) + dots", "cands": "seconded (S+K+N+D+D)", "chosen": "seconded", "conf": "high"}, {"num": "#8", "ink_glyph": "assets/neon/glyphs/byu_job_smith_1853_p007_l15_8_ink.webp", "edt_glyph": "assets/neon/glyphs/byu_job_smith_1853_p007_l15_8_edt.webp", "stroke_names": "Bee + 1st-pos diphthong (ay) [grammalogue]", "obs": "RED B + GOLD V (AY)", "cands": "by", "chosen": "by", "conf": "high"}, {"num": "#9", "ink_glyph": "assets/neon/glyphs/byu_job_smith_1853_p007_l15_9_ink.webp", "edt_glyph": "assets/neon/glyphs/byu_job_smith_1853_p007_l15_9_edt.webp", "stroke_names": "El + 2nd-pos light dot + Dee [pioneer contraction]", "obs": "BLUE L + GOLD EH dot + RED D", "cands": "Elder", "chosen": "Elder", "conf": "high"}, {"num": "#10", "ink_glyph": "assets/neon/glyphs/byu_job_smith_1853_p007_l15_10_ink.webp", "edt_glyph": "assets/neon/glyphs/byu_job_smith_1853_p007_l15_10_edt.webp", "stroke_names": "Bee + Ray + circle-s + En + dash vowel", "obs": "RED B (\\60) + BLUE R_UP + GOLD S-circle + BLUE N + dash", "cands": "Benson, Beeson, Branson, Batson (B+R?+S+N)", "chosen": "[B-R-S-N?]", "conf": "med"}, {"num": "#11", "ink_glyph": "assets/neon/glyphs/byu_job_smith_1853_p007_l15_11_ink.webp", "edt_glyph": "assets/neon/glyphs/byu_job_smith_1853_p007_l15_11_edt.webp", "stroke_names": "Thee (halved: t, 1st-pos) [grammalogue: that]", "obs": "RED halved DH (() curve", "cands": "that", "chosen": "that", "conf": "high"}, {"num": "#12", "ink_glyph": "assets/neon/glyphs/byu_job_smith_1853_p007_l15_12_ink.webp", "edt_glyph": "assets/neon/glyphs/byu_job_smith_1853_p007_l15_12_edt.webp", "stroke_names": "1st-pos Way semicircle [grammalogue: we]", "obs": "GOLD open-right semicircle/angle, pos 1", "cands": "we", "chosen": "we", "conf": "high"}, {"num": "#13", "ink_glyph": "assets/neon/glyphs/byu_job_smith_1853_p007_l15_13_ink.webp", "edt_glyph": "assets/neon/glyphs/byu_job_smith_1853_p007_l15_13_edt.webp", "stroke_names": "circle-s + Ess + Tee + En + 2nd-pos heavy dot", "obs": "GOLD S-circle + BLUE S + T + N dish + EY dot", "cands": "sustain", "chosen": "sustain", "conf": "high"}, {"num": "#14", "ink_glyph": "assets/neon/glyphs/byu_job_smith_1853_p007_l15_14_ink.webp", "edt_glyph": "assets/neon/glyphs/byu_job_smith_1853_p007_l15_14_edt.webp", "stroke_names": "El + 2nd-pos light dot + Dee [pioneer contraction]", "obs": "BLUE L + GOLD EH dot + RED D", "cands": "Elder", "chosen": "Elder", "conf": "high"}]}, {"id": "byu_job_smith_1853_p007_l16", "collection": "job_smith_1853", "manuscript": "Job Smith 1853 British Mission Journal (BYU MSS 881, p. 46 / p007)", "date_header": "Conference at Wellingborough, Oct. 2nd, 1853 (Sustaining Motion 1 cont., Line 16)", "edition": "1852 (9th Ed. Pitman)", "decoded_text": "Samuel [Parks/Perks?] as President of the [? Branch name] Branch. Carried.", "readable_highlight": "Samuel [Parks/Perks?] as President of the [? Branch name] Branch. Carried.", "confidence": "11 of 13 outlines clear; surname #3 and branch name #8 marked [?].", "web_img": "assets/neon/byu_job_smith_1853_p007_l16_web_3x.webp", "banded_img": "assets/neon/byu_job_smith_1853_p007_l16_crypto_6x_banded.webp", "proofs": [{"num": "#1-#2", "ink_glyph": "assets/neon/glyphs/byu_job_smith_1853_p007_l16_1_2_ink.webp", "edt_glyph": "assets/neon/glyphs/byu_job_smith_1853_p007_l16_1_2_edt.webp", "stroke_names": "circle-s + Em + 3rd-pos light dot + El", "obs": "GOLD S-circle + BLUE M + GOLD AE dot + BLUE L (/)", "cands": "Samuel (S+AE+M+Y+L)", "chosen": "Samuel", "conf": "high"}, {"num": "#3", "ink_glyph": "assets/neon/glyphs/byu_job_smith_1853_p007_l16_3_ink.webp", "edt_glyph": "assets/neon/glyphs/byu_job_smith_1853_p007_l16_3_edt.webp", "stroke_names": "Pee + Ray + dot vowel + Kay + circle-s", "obs": "BLUE P (\\) + BLUE R_UP (/) + GOLD dot + BLUE K (--) + GOLD S-circle", "cands": "Parks, Perks, Prince (P+R+K/N+S)", "chosen": "[Parks/Perks?]", "conf": "med"}, {"num": "#4", "ink_glyph": "assets/neon/glyphs/byu_job_smith_1853_p007_l16_4_ink.webp", "edt_glyph": "assets/neon/glyphs/byu_job_smith_1853_p007_l16_4_edt.webp", "stroke_names": "2nd-pos small circle-s [grammalogue: as/has]", "obs": "GOLD small circle, pos 2", "cands": "as", "chosen": "as", "conf": "high"}, {"num": "#5", "ink_glyph": "assets/neon/glyphs/byu_job_smith_1853_p007_l16_5_ink.webp", "edt_glyph": "assets/neon/glyphs/byu_job_smith_1853_p007_l16_5_edt.webp", "stroke_names": "Pee (r-hook) + circle-s + Dee + n-hook (halved: t)", "obs": "BLUE PR + GOLD S-circle + RED D/NT", "cands": "President", "chosen": "President", "conf": "high"}, {"num": "#6", "ink_glyph": "assets/neon/glyphs/byu_job_smith_1853_p007_l16_6_ink.webp", "edt_glyph": "assets/neon/glyphs/byu_job_smith_1853_p007_l16_6_edt.webp", "stroke_names": "1st-pos light oblique dash [grammalogue: of]", "obs": "GOLD light \\ dash, pos 1", "cands": "of", "chosen": "of", "conf": "high"}, {"num": "#7", "ink_glyph": "assets/neon/glyphs/byu_job_smith_1853_p007_l16_7_ink.webp", "edt_glyph": "assets/neon/glyphs/byu_job_smith_1853_p007_l16_7_edt.webp", "stroke_names": "1st-pos heavy dot [1852 grammalogue: the]", "obs": "GOLD heavy dot, pos 1 (1852)", "cands": "the", "chosen": "the", "conf": "high"}, {"num": "#8-#9", "ink_glyph": "assets/neon/glyphs/byu_job_smith_1853_p007_l16_8_9_ink.webp", "edt_glyph": "assets/neon/glyphs/byu_job_smith_1853_p007_l16_8_9_edt.webp", "stroke_names": "Way/El + En/Ing + Em/Bee + Dee (compound proper noun)", "obs": "Multi-stroke proper noun (W/L + N/NG + M/B + D)", "cands": "Wellingborough / local Bedfordshire branch", "chosen": "[? Branch name]", "conf": "low"}, {"num": "#10-#11", "ink_glyph": "assets/neon/glyphs/byu_job_smith_1853_p007_l16_10_11_ink.webp", "edt_glyph": "assets/neon/glyphs/byu_job_smith_1853_p007_l16_10_11_edt.webp", "stroke_names": "Bee (r-hook) + En + 3rd-pos light dot + Chay + Pitman x-stop", "obs": "RED BR hook + BLUE N dish + GOLD dot + BLUE CH (/60) + RED x", "cands": "Branch. (B+R+AE+N+CH)", "chosen": "Branch.", "conf": "high"}, {"num": "#12-#13", "ink_glyph": "assets/neon/glyphs/byu_job_smith_1853_p007_l16_12_13_ink.webp", "edt_glyph": "assets/neon/glyphs/byu_job_smith_1853_p007_l16_12_13_edt.webp", "stroke_names": "Kay + Ray + Dee + Pitman x-stop", "obs": "BLUE K (--) + BLUE R_UP (/) + RED D (|) + RED x", "cands": "Carried. (K+R+D)", "chosen": "Carried.", "conf": "high"}]}, {"id": "byu_job_smith_1853_p007_l17", "collection": "job_smith_1853", "manuscript": "Job Smith 1853 British Mission Journal (BYU MSS 881, p. 46 / p007)", "date_header": "Conference at Wellingborough, Oct. 2nd, 1853 (Sustaining Motion 2, Line 17)", "edition": "1852 (9th Ed. Pitman)", "decoded_text": "Also proposed and seconded that we sustain Elder Samuel [B-R-S-N?] as President of", "readable_highlight": "Also proposed and seconded that we sustain Elder Samuel [B-R-S-N?] as President of", "confidence": "16 of 17 outlines clear (matches standard sustaining wording).", "web_img": "assets/neon/byu_job_smith_1853_p007_l17_web_3x.webp", "banded_img": "assets/neon/byu_job_smith_1853_p007_l17_crypto_6x_banded.webp", "proofs": [{"num": "#1", "ink_glyph": "assets/neon/glyphs/byu_job_smith_1853_p007_l17_1_ink.webp", "edt_glyph": "assets/neon/glyphs/byu_job_smith_1853_p007_l17_1_edt.webp", "stroke_names": "El + Ess + 2nd-pos heavy dash", "obs": "BLUE L (/) + S ()) + GOLD OW dash", "cands": "Also (L+S+OW)", "chosen": "Also", "conf": "high"}, {"num": "#2", "ink_glyph": "assets/neon/glyphs/byu_job_smith_1853_p007_l17_2_ink.webp", "edt_glyph": "assets/neon/glyphs/byu_job_smith_1853_p007_l17_2_edt.webp", "stroke_names": "Pee (r-hook) + Pee + st-loop (voiced -zd) + 2nd-pos heavy dashes", "obs": "BLUE PR + P + GOLD ST/ZD-loop + two OW dashes", "cands": "proposed", "chosen": "proposed", "conf": "high"}, {"num": "#3", "ink_glyph": "assets/neon/glyphs/byu_job_smith_1853_p007_l17_3_ink.webp", "edt_glyph": "assets/neon/glyphs/byu_job_smith_1853_p007_l17_3_edt.webp", "stroke_names": "2nd-pos light dot [1852 grammalogue: and]", "obs": "GOLD light dot, pos 2 (1852)", "cands": "and", "chosen": "and", "conf": "high"}, {"num": "#4", "ink_glyph": "assets/neon/glyphs/byu_job_smith_1853_p007_l17_4_ink.webp", "edt_glyph": "assets/neon/glyphs/byu_job_smith_1853_p007_l17_4_edt.webp", "stroke_names": "circle-s + Kay + En + Dee (halved: d) + vowel dots", "obs": "GOLD S-circle + BLUE K + N + RED DD + dots", "cands": "seconded", "chosen": "seconded", "conf": "high"}, {"num": "#5", "ink_glyph": "assets/neon/glyphs/byu_job_smith_1853_p007_l17_5_ink.webp", "edt_glyph": "assets/neon/glyphs/byu_job_smith_1853_p007_l17_5_edt.webp", "stroke_names": "Thee (halved: t, 1st-pos) [grammalogue: that]", "obs": "RED halved DH (() curve", "cands": "that", "chosen": "that", "conf": "high"}, {"num": "#6", "ink_glyph": "assets/neon/glyphs/byu_job_smith_1853_p007_l17_6_ink.webp", "edt_glyph": "assets/neon/glyphs/byu_job_smith_1853_p007_l17_6_edt.webp", "stroke_names": "1st-pos Way semicircle [grammalogue: we]", "obs": "GOLD semicircle/angle, pos 1", "cands": "we", "chosen": "we", "conf": "high"}, {"num": "#7", "ink_glyph": "assets/neon/glyphs/byu_job_smith_1853_p007_l17_7_ink.webp", "edt_glyph": "assets/neon/glyphs/byu_job_smith_1853_p007_l17_7_edt.webp", "stroke_names": "circle-s + Ess + Tee + n-hook", "obs": "GOLD S-circle + S + T + N-hook", "cands": "sustain", "chosen": "sustain", "conf": "high"}, {"num": "#8-#10", "ink_glyph": "assets/neon/glyphs/byu_job_smith_1853_p007_l17_8_10_ink.webp", "edt_glyph": "assets/neon/glyphs/byu_job_smith_1853_p007_l17_8_10_edt.webp", "stroke_names": "El + 2nd-pos light dot + Dee [pioneer contraction]", "obs": "BLUE L + GOLD EH dot + RED D", "cands": "Elder", "chosen": "Elder", "conf": "high"}, {"num": "#11-#12", "ink_glyph": "assets/neon/glyphs/byu_job_smith_1853_p007_l17_11_12_ink.webp", "edt_glyph": "assets/neon/glyphs/byu_job_smith_1853_p007_l17_11_12_edt.webp", "stroke_names": "circle-s + Em + El", "obs": "GOLD S-circle + BLUE M + L", "cands": "Samuel", "chosen": "Samuel", "conf": "high"}, {"num": "#13", "ink_glyph": "assets/neon/glyphs/byu_job_smith_1853_p007_l17_13_ink.webp", "edt_glyph": "assets/neon/glyphs/byu_job_smith_1853_p007_l17_13_edt.webp", "stroke_names": "Bee + Ray + circle-s + En", "obs": "RED B + BLUE R_UP + GOLD S-circle + BLUE N", "cands": "Beeson, Benson, Branson (same surname as l15 #10)", "chosen": "[B-R-S-N?]", "conf": "med"}, {"num": "#14", "ink_glyph": "assets/neon/glyphs/byu_job_smith_1853_p007_l17_14_ink.webp", "edt_glyph": "assets/neon/glyphs/byu_job_smith_1853_p007_l17_14_edt.webp", "stroke_names": "2nd-pos small circle-s [grammalogue: as/has]", "obs": "GOLD small circle, pos 2", "cands": "as", "chosen": "as", "conf": "high"}, {"num": "#15-#16", "ink_glyph": "assets/neon/glyphs/byu_job_smith_1853_p007_l17_15_16_ink.webp", "edt_glyph": "assets/neon/glyphs/byu_job_smith_1853_p007_l17_15_16_edt.webp", "stroke_names": "Pee (r-hook) + circle-s + Dee + n-hook (halved: t)", "obs": "BLUE PR + GOLD S-circle + RED D/NT", "cands": "President", "chosen": "President", "conf": "high"}, {"num": "#17", "ink_glyph": "assets/neon/glyphs/byu_job_smith_1853_p007_l17_17_ink.webp", "edt_glyph": "assets/neon/glyphs/byu_job_smith_1853_p007_l17_17_edt.webp", "stroke_names": "1st-pos light oblique dash [grammalogue: of]", "obs": "BLUE/RED light \\ dash, pos 1", "cands": "of", "chosen": "of", "conf": "high"}]}, {"id": "byu_job_smith_1853_p005_l04", "collection": "job_smith_1853", "manuscript": "Job Smith 1853 British Mission Journal (BYU MSS 881, p. 24 / p005)", "date_header": "September 26, 1853 Journal Entry (Line 4)", "edition": "1852 (9th Ed. Pitman)", "decoded_text": "from Elder [Dorr/Duel?]. Monday 26th [in] to [? W-N-B-R] to from [a] [? K+S] of [? PR+AY+R] [? B+D+N]", "readable_highlight": "from Elder [Dorr/Duel?]. Monday 26th ...", "confidence": "Calendar-verified (Sept. 26, 1853 fell on Monday). Opening 7 outlines clear; trailing strokes marked [?].", "web_img": "assets/neon/byu_job_smith_1853_p005_l04_web_3x.webp", "banded_img": "assets/neon/byu_job_smith_1853_p005_l04_crypto_6x_banded.webp", "proofs": [{"num": "#1", "ink_glyph": "assets/neon/glyphs/byu_job_smith_1853_p005_l04_1_ink.webp", "edt_glyph": "assets/neon/glyphs/byu_job_smith_1853_p005_l04_1_edt.webp", "stroke_names": "Ef (r-hook, 2nd-pos) [grammalogue: from]", "obs": "BLUE FR initial R-hook curve", "cands": "from", "chosen": "from", "conf": "high"}, {"num": "#2", "ink_glyph": "assets/neon/glyphs/byu_job_smith_1853_p005_l04_2_ink.webp", "edt_glyph": "assets/neon/glyphs/byu_job_smith_1853_p005_l04_2_edt.webp", "stroke_names": "El + 2nd-pos light dot + Dee [pioneer contraction]", "obs": "BLUE L + GOLD EH dot + RED D", "cands": "Elder", "chosen": "Elder", "conf": "high"}, {"num": "#3-#4", "ink_glyph": "assets/neon/glyphs/byu_job_smith_1853_p005_l04_3_4_ink.webp", "edt_glyph": "assets/neon/glyphs/byu_job_smith_1853_p005_l04_3_4_edt.webp", "stroke_names": "Dee + Ray + dash vowel + Pitman x-stop", "obs": "RED D + BLUE R_UP + GOLD dash + RED x", "cands": "Dorr, Duel (same Elder as p007)", "chosen": "[Dorr/Duel?].", "conf": "med"}, {"num": "#5", "ink_glyph": "assets/neon/glyphs/byu_job_smith_1853_p005_l04_5_ink.webp", "edt_glyph": "assets/neon/glyphs/byu_job_smith_1853_p005_l04_5_edt.webp", "stroke_names": "Em + n-hook + Dee + 2nd-pos heavy dot", "obs": "BLUE M + N-hook + RED D (|) + GOLD EY dot", "cands": "Monday (M+AH+N+D+EY; Sept 26, 1853 was Monday)", "chosen": "Monday", "conf": "high"}, {"num": "#6-#7", "ink_glyph": "assets/neon/glyphs/byu_job_smith_1853_p005_l04_6_7_ink.webp", "edt_glyph": "assets/neon/glyphs/byu_job_smith_1853_p005_l04_6_7_edt.webp", "stroke_names": "Longhand numeral (26) + Ith", "obs": "Longhand 26 + BLUE TH (() curve", "cands": "26th", "chosen": "26th", "conf": "high"}, {"num": "#8", "ink_glyph": "assets/neon/glyphs/byu_job_smith_1853_p005_l04_8_ink.webp", "edt_glyph": "assets/neon/glyphs/byu_job_smith_1853_p005_l04_8_edt.webp", "stroke_names": "En (1st-pos) + dot vowel [grammalogue: in]", "obs": "BLUE N dish + GOLD dot", "cands": "in, went, morning", "chosen": "[in]", "conf": "med"}, {"num": "#9", "ink_glyph": "assets/neon/glyphs/byu_job_smith_1853_p005_l04_9_ink.webp", "edt_glyph": "assets/neon/glyphs/byu_job_smith_1853_p005_l04_9_edt.webp", "stroke_names": "2nd-pos light oblique dash [grammalogue: to]", "obs": "GOLD light \\ dash, pos 2", "cands": "to", "chosen": "to", "conf": "high"}, {"num": "#10", "ink_glyph": "assets/neon/glyphs/byu_job_smith_1853_p005_l04_10_ink.webp", "edt_glyph": "assets/neon/glyphs/byu_job_smith_1853_p005_l04_10_edt.webp", "stroke_names": "Way/Ith + En + Bee + Ray (place-name compound)", "obs": "RED/BLUE multi-stroke place name (W/TH + N + B + R_UP)", "cands": "Wellingborough / Northampton / Bedford", "chosen": "[? W-N-B-R]", "conf": "low"}, {"num": "#11", "ink_glyph": "assets/neon/glyphs/byu_job_smith_1853_p005_l04_11_ink.webp", "edt_glyph": "assets/neon/glyphs/byu_job_smith_1853_p005_l04_11_edt.webp", "stroke_names": "2nd-pos light oblique dash [grammalogue: to]", "obs": "RED/BLUE \\ dash, pos 2", "cands": "to", "chosen": "to", "conf": "med"}, {"num": "#12-#13", "ink_glyph": "assets/neon/glyphs/byu_job_smith_1853_p005_l04_12_13_ink.webp", "edt_glyph": "assets/neon/glyphs/byu_job_smith_1853_p005_l04_12_13_edt.webp", "stroke_names": "Ef (r-hook, 2nd-pos) [grammalogue: from]", "obs": "BLUE FR hook curve", "cands": "from", "chosen": "from", "conf": "high"}, {"num": "#16", "ink_glyph": "assets/neon/glyphs/byu_job_smith_1853_p005_l04_16_ink.webp", "edt_glyph": "assets/neon/glyphs/byu_job_smith_1853_p005_l04_16_edt.webp", "stroke_names": "1st-pos light oblique dash [grammalogue: of]", "obs": "GOLD \\ dash, pos 1", "cands": "of", "chosen": "of", "conf": "high"}, {"num": "#17-#18", "ink_glyph": "assets/neon/glyphs/byu_job_smith_1853_p005_l04_17_18_ink.webp", "edt_glyph": "assets/neon/glyphs/byu_job_smith_1853_p005_l04_17_18_edt.webp", "stroke_names": "Pee (r-hook) + diphthong (ay) + Ar; Bee + Dee + En", "obs": "BLUE PR + V diphthong + R; RED B + D + N", "cands": "prayer/brother; bidden/burden/Bedford", "chosen": "[? PR+AY+R] [? B+D+N]", "conf": "low"}]}, {"id": "byu_job_smith_1853_p010_l02", "collection": "job_smith_1853", "manuscript": "Job Smith 1853 British Mission Journal (BYU MSS 881, p. 97 / p010)", "date_header": "Personal Prayer (Line 2)", "edition": "1852 (9th Ed. Pitman)", "decoded_text": "[? MP/M] of. I ask thee, O God, if it please thee to deliver me from them, and [? T+AE]", "readable_highlight": "I ask thee, O God, if it please thee to deliver me from them,", "confidence": "15 of 16 core prayer words clear with 1852 shading and vowel dots; 1 outline marked [?].", "web_img": "assets/neon/byu_job_smith_1853_p010_l02_web_3x.webp", "banded_img": "assets/neon/byu_job_smith_1853_p010_l02_crypto_6x_banded.webp", "proofs": [{"num": "#4", "ink_glyph": "assets/neon/glyphs/byu_job_smith_1853_p010_l02_4_ink.webp", "edt_glyph": "assets/neon/glyphs/byu_job_smith_1853_p010_l02_4_edt.webp", "stroke_names": "1st-pos diphthong (ay) [grammalogue: I]", "obs": "GOLD/RED V diphthong, pos 1", "cands": "I", "chosen": "I", "conf": "high"}, {"num": "#5", "ink_glyph": "assets/neon/glyphs/byu_job_smith_1853_p010_l02_5_ink.webp", "edt_glyph": "assets/neon/glyphs/byu_job_smith_1853_p010_l02_5_edt.webp", "stroke_names": "Ess + Kay (1852 unvocalized vowel)", "obs": "MAGENTA S ()) + BLUE K (--)", "cands": "ask, seek (S+K)", "chosen": "ask", "conf": "high"}, {"num": "#6", "ink_glyph": "assets/neon/glyphs/byu_job_smith_1853_p010_l02_6_ink.webp", "edt_glyph": "assets/neon/glyphs/byu_job_smith_1853_p010_l02_6_edt.webp", "stroke_names": "Thee + 1st-pos heavy dot (1852 scale: ee)", "obs": "RED DH (() + GOLD 1st-place dot (IY in 1852)", "cands": "thee (DH+IY)", "chosen": "thee", "conf": "high"}, {"num": "#7", "ink_glyph": "assets/neon/glyphs/byu_job_smith_1853_p010_l02_7_ink.webp", "edt_glyph": "assets/neon/glyphs/byu_job_smith_1853_p010_l02_7_edt.webp", "stroke_names": "2nd-pos heavy vertical dash [grammalogue: O/oh]", "obs": "RED heavy vertical dash, pos 2", "cands": "O, oh, owe", "chosen": "O", "conf": "high"}, {"num": "#8", "ink_glyph": "assets/neon/glyphs/byu_job_smith_1853_p010_l02_8_ink.webp", "edt_glyph": "assets/neon/glyphs/byu_job_smith_1853_p010_l02_8_edt.webp", "stroke_names": "Gay (halved: d, 1st-pos) [grammalogue: God]", "obs": "RED halved G (--), pos 1", "cands": "God (halved G pos 1)", "chosen": "God", "conf": "high"}, {"num": "#9", "ink_glyph": "assets/neon/glyphs/byu_job_smith_1853_p010_l02_9_ink.webp", "edt_glyph": "assets/neon/glyphs/byu_job_smith_1853_p010_l02_9_edt.webp", "stroke_names": "1st-pos light dot (1852 scale: ih) + Ef", "obs": "GOLD 1st-place dot (IH in 1852) + BLUE F curve", "cands": "if (IH+F)", "chosen": "if", "conf": "high"}, {"num": "#10", "ink_glyph": "assets/neon/glyphs/byu_job_smith_1853_p010_l02_10_ink.webp", "edt_glyph": "assets/neon/glyphs/byu_job_smith_1853_p010_l02_10_edt.webp", "stroke_names": "Tee (2nd-pos) [grammalogue: it]", "obs": "BLUE T (|) vertical, pos 2", "cands": "it", "chosen": "it", "conf": "high"}, {"num": "#11", "ink_glyph": "assets/neon/glyphs/byu_job_smith_1853_p010_l02_11_ink.webp", "edt_glyph": "assets/neon/glyphs/byu_job_smith_1853_p010_l02_11_edt.webp", "stroke_names": "Pee (l-hook) + 1st-pos heavy dot + circle-s", "obs": "BLUE PL initial L-hook + GOLD IY dot + GOLD S-circle", "cands": "please (P+L+IY+Z)", "chosen": "please", "conf": "high"}, {"num": "#12", "ink_glyph": "assets/neon/glyphs/byu_job_smith_1853_p010_l02_12_ink.webp", "edt_glyph": "assets/neon/glyphs/byu_job_smith_1853_p010_l02_12_edt.webp", "stroke_names": "Thee (heavy vertical curve) [grammalogue: thee]", "obs": "RED DH (() heavy vertical curve", "cands": "thee", "chosen": "thee", "conf": "high"}, {"num": "#13", "ink_glyph": "assets/neon/glyphs/byu_job_smith_1853_p010_l02_13_ink.webp", "edt_glyph": "assets/neon/glyphs/byu_job_smith_1853_p010_l02_13_edt.webp", "stroke_names": "2nd-pos light oblique dash [grammalogue: to]", "obs": "RED/light \\ dash, pos 2", "cands": "to", "chosen": "to", "conf": "high"}, {"num": "#14-#15", "ink_glyph": "assets/neon/glyphs/byu_job_smith_1853_p010_l02_14_15_ink.webp", "edt_glyph": "assets/neon/glyphs/byu_job_smith_1853_p010_l02_14_15_edt.webp", "stroke_names": "Dee + El + Vee [grammalogue: deliver]", "obs": "RED D (|) + BLUE L (/) + RED V (\\ curve)", "cands": "deliver (D+L+V)", "chosen": "deliver", "conf": "high"}, {"num": "#16-#17", "ink_glyph": "assets/neon/glyphs/byu_job_smith_1853_p010_l02_16_17_ink.webp", "edt_glyph": "assets/neon/glyphs/byu_job_smith_1853_p010_l02_16_17_edt.webp", "stroke_names": "Em + 1st-pos heavy dot (1852 scale: ee)", "obs": "BLUE M arch + GOLD 1st-place dot (IY in 1852)", "cands": "me (M+IY)", "chosen": "me", "conf": "high"}, {"num": "#18", "ink_glyph": "assets/neon/glyphs/byu_job_smith_1853_p010_l02_18_ink.webp", "edt_glyph": "assets/neon/glyphs/byu_job_smith_1853_p010_l02_18_edt.webp", "stroke_names": "Ef (r-hook, 2nd-pos) [grammalogue: from]", "obs": "BLUE FR initial R-hook curve", "cands": "from", "chosen": "from", "conf": "high"}, {"num": "#19-#20", "ink_glyph": "assets/neon/glyphs/byu_job_smith_1853_p010_l02_19_20_ink.webp", "edt_glyph": "assets/neon/glyphs/byu_job_smith_1853_p010_l02_19_20_edt.webp", "stroke_names": "Thee (2nd-pos) [grammalogue: them] + comma", "obs": "RED DH (() curve + comma", "cands": "them,", "chosen": "them,", "conf": "high"}, {"num": "#21", "ink_glyph": "assets/neon/glyphs/byu_job_smith_1853_p010_l02_21_ink.webp", "edt_glyph": "assets/neon/glyphs/byu_job_smith_1853_p010_l02_21_edt.webp", "stroke_names": "Upward oblique tick [grammalogue: and]", "obs": "RED upward / tick", "cands": "and, all", "chosen": "and", "conf": "med"}]}, {"id": "byu_job_smith_1853_p010_l03", "collection": "job_smith_1853", "manuscript": "Job Smith 1853 British Mission Journal (BYU MSS 881, p. 97 / p010)", "date_header": "Personal Prayer (Line 3)", "edition": "1852 (9th Ed. Pitman)", "decoded_text": "[? N+K/M+S] my [spirit/servant?] that I may [? V+bar] thee. And that I may [? OW+V+bar] by [? D+K+S], I [? Z+M+AY] to [do?]", "readable_highlight": "... my [spirit?] that I may [?] thee. And that I may [?] by ...", "confidence": "Parallel clause structure clear; underlined verb marked [?].", "web_img": "assets/neon/byu_job_smith_1853_p010_l03_web_3x.webp", "banded_img": "assets/neon/byu_job_smith_1853_p010_l03_crypto_6x_banded.webp", "proofs": [{"num": "#2", "ink_glyph": "assets/neon/glyphs/byu_job_smith_1853_p010_l03_2_ink.webp", "edt_glyph": "assets/neon/glyphs/byu_job_smith_1853_p010_l03_2_edt.webp", "stroke_names": "Em + 1st-pos diphthong (ay)", "obs": "BLUE M arch + GOLD V diphthong (AY)", "cands": "my (M+AY)", "chosen": "my", "conf": "high"}, {"num": "#3", "ink_glyph": "assets/neon/glyphs/byu_job_smith_1853_p010_l03_3_ink.webp", "edt_glyph": "assets/neon/glyphs/byu_job_smith_1853_p010_l03_3_edt.webp", "stroke_names": "circle-s + Pee/Ef (r-hook) + Tee/Dee (halved)", "obs": "BLUE S-circle + curved F/P + R + T/D", "cands": "spirit, servant, suffered", "chosen": "[spirit/servant?]", "conf": "med"}, {"num": "#4", "ink_glyph": "assets/neon/glyphs/byu_job_smith_1853_p010_l03_4_ink.webp", "edt_glyph": "assets/neon/glyphs/byu_job_smith_1853_p010_l03_4_edt.webp", "stroke_names": "Thee (halved: t, 1st-pos) [grammalogue: that]", "obs": "RED halved DH (() curve", "cands": "that", "chosen": "that", "conf": "high"}, {"num": "#5", "ink_glyph": "assets/neon/glyphs/byu_job_smith_1853_p010_l03_5_ink.webp", "edt_glyph": "assets/neon/glyphs/byu_job_smith_1853_p010_l03_5_edt.webp", "stroke_names": "1st-pos diphthong (ay) [grammalogue: I]", "obs": "GOLD V diphthong, pos 1", "cands": "I", "chosen": "I", "conf": "high"}, {"num": "#6", "ink_glyph": "assets/neon/glyphs/byu_job_smith_1853_p010_l03_6_ink.webp", "edt_glyph": "assets/neon/glyphs/byu_job_smith_1853_p010_l03_6_edt.webp", "stroke_names": "Em + 2nd-pos heavy dot (ay)", "obs": "BLUE M arch + GOLD EY dot (pos 2)", "cands": "may (M+EY)", "chosen": "may", "conf": "high"}, {"num": "#7", "ink_glyph": "assets/neon/glyphs/byu_job_smith_1853_p010_l03_7_ink.webp", "edt_glyph": "assets/neon/glyphs/byu_job_smith_1853_p010_l03_7_edt.webp", "stroke_names": "Vee (or thickened Ar + Dee) + horizontal bar", "obs": "RED V curve (or thickened RD) + BLUE horizontal bar underneath", "cands": "serve/love/obey/overcome (ambiguous bar)", "chosen": "[? V+bar]", "conf": "low"}, {"num": "#8-#9", "ink_glyph": "assets/neon/glyphs/byu_job_smith_1853_p010_l03_8_9_ink.webp", "edt_glyph": "assets/neon/glyphs/byu_job_smith_1853_p010_l03_8_9_edt.webp", "stroke_names": "Thee (heavy curve) + Pitman x-stop", "obs": "RED DH (() + RED x stop", "cands": "thee.", "chosen": "thee.", "conf": "high"}, {"num": "#10", "ink_glyph": "assets/neon/glyphs/byu_job_smith_1853_p010_l03_10_ink.webp", "edt_glyph": "assets/neon/glyphs/byu_job_smith_1853_p010_l03_10_edt.webp", "stroke_names": "2nd-pos light dot [1852 grammalogue: and]", "obs": "GOLD light dot, pos 2 (1852)", "cands": "And", "chosen": "And", "conf": "high"}, {"num": "#11", "ink_glyph": "assets/neon/glyphs/byu_job_smith_1853_p010_l03_11_ink.webp", "edt_glyph": "assets/neon/glyphs/byu_job_smith_1853_p010_l03_11_edt.webp", "stroke_names": "Thee (halved: t, 1st-pos) [grammalogue: that]", "obs": "RED halved DH (() curve", "cands": "that", "chosen": "that", "conf": "high"}, {"num": "#12", "ink_glyph": "assets/neon/glyphs/byu_job_smith_1853_p010_l03_12_ink.webp", "edt_glyph": "assets/neon/glyphs/byu_job_smith_1853_p010_l03_12_edt.webp", "stroke_names": "1st-pos diphthong (ay) [grammalogue: I]", "obs": "RED V diphthong, pos 1", "cands": "I", "chosen": "I", "conf": "high"}, {"num": "#13", "ink_glyph": "assets/neon/glyphs/byu_job_smith_1853_p010_l03_13_ink.webp", "edt_glyph": "assets/neon/glyphs/byu_job_smith_1853_p010_l03_13_edt.webp", "stroke_names": "Em + 2nd-pos heavy dot (ay)", "obs": "GOLD/BLUE M arch + GOLD EY dot", "cands": "may", "chosen": "may", "conf": "high"}, {"num": "#14", "ink_glyph": "assets/neon/glyphs/byu_job_smith_1853_p010_l03_14_ink.webp", "edt_glyph": "assets/neon/glyphs/byu_job_smith_1853_p010_l03_14_edt.webp", "stroke_names": "Vee + 2nd-pos heavy dash + horizontal bar", "obs": "RED V curve + GOLD OW dash + BLUE bar", "cands": "same root verb as #7", "chosen": "[? OW+V+bar]", "conf": "low"}, {"num": "#15", "ink_glyph": "assets/neon/glyphs/byu_job_smith_1853_p010_l03_15_ink.webp", "edt_glyph": "assets/neon/glyphs/byu_job_smith_1853_p010_l03_15_edt.webp", "stroke_names": "Bee + 1st-pos diphthong (ay) [grammalogue]", "obs": "RED B + GOLD V diphthong (AY)", "cands": "by", "chosen": "by", "conf": "high"}, {"num": "#17", "ink_glyph": "assets/neon/glyphs/byu_job_smith_1853_p010_l03_17_ink.webp", "edt_glyph": "assets/neon/glyphs/byu_job_smith_1853_p010_l03_17_edt.webp", "stroke_names": "1st-pos diphthong (ay) [grammalogue: I]", "obs": "RED V diphthong, pos 1", "cands": "I", "chosen": "I", "conf": "high"}, {"num": "#19", "ink_glyph": "assets/neon/glyphs/byu_job_smith_1853_p010_l03_19_ink.webp", "edt_glyph": "assets/neon/glyphs/byu_job_smith_1853_p010_l03_19_edt.webp", "stroke_names": "2nd-pos light oblique dash [grammalogue: to]", "obs": "GOLD light \\ dash, pos 2", "cands": "to", "chosen": "to", "conf": "high"}]}, {"id": "talmage_1924_p050_sun8_l03", "collection": "talmage_1924_1932", "manuscript": "Apostle James E. Talmage Shorthand Pocket Diary (BYU, June 1924, p. 50)", "date_header": "Sunday, June 8, 1924 (University of Utah Baccalaureate)", "edition": "1858+ (Centenary Isaac Pitman Reporting Style)", "decoded_text": "U of U baccalaureate sermon at 4 pm:", "readable_highlight": "U of U baccalaureate sermon at 4 pm:", "confidence": "All words clear; corroborated by Talmage's pencil margin note 'Bac U of U' two days before U of U Commencement.", "web_img": "assets/neon/talmage_1924_p050_sun8_l03_web_3x.webp", "banded_img": "assets/neon/talmage_1924_p050_sun8_l03_crypto_6x_banded.webp", "proofs": [{"num": "#1", "ink_glyph": "assets/neon/glyphs/talmage_1924_p050_sun8_l03_1_ink.webp", "edt_glyph": "assets/neon/glyphs/talmage_1924_p050_sun8_l03_1_edt.webp", "stroke_names": "Longhand capital (U)", "obs": "Longhand capital U", "cands": "U (University)", "chosen": "U", "conf": "high"}, {"num": "#2", "ink_glyph": "assets/neon/glyphs/talmage_1924_p050_sun8_l03_2_ink.webp", "edt_glyph": "assets/neon/glyphs/talmage_1924_p050_sun8_l03_2_edt.webp", "stroke_names": "1st-pos light oblique dash [grammalogue: of]", "obs": "GOLD light \\ dash, pos 1", "cands": "of", "chosen": "of", "conf": "high"}, {"num": "#3", "ink_glyph": "assets/neon/glyphs/talmage_1924_p050_sun8_l03_3_ink.webp", "edt_glyph": "assets/neon/glyphs/talmage_1924_p050_sun8_l03_3_edt.webp", "stroke_names": "Longhand capital (U)", "obs": "Longhand capital U", "cands": "U (Utah)", "chosen": "U", "conf": "high"}, {"num": "#5", "ink_glyph": "assets/neon/glyphs/talmage_1924_p050_sun8_l03_5_ink.webp", "edt_glyph": "assets/neon/glyphs/talmage_1924_p050_sun8_l03_5_edt.webp", "stroke_names": "Bee/En + circle-s + Kay/Ray [reporting contraction]", "obs": "Reporting contraction (N/B + S-circle + K/R)", "cands": "baccalaureate / service", "chosen": "baccalaureate", "conf": "high"}, {"num": "#6", "ink_glyph": "assets/neon/glyphs/talmage_1924_p050_sun8_l03_6_ink.webp", "edt_glyph": "assets/neon/glyphs/talmage_1924_p050_sun8_l03_6_edt.webp", "stroke_names": "Ess + 2nd-pos dot + Em + n-hook + dash vowel", "obs": "RED/MAGENTA S ()) + GOLD ER dot + BLUE M + N-hook + GOLD dash", "cands": "sermon (S+ER+M+N)", "chosen": "sermon", "conf": "high"}, {"num": "#7", "ink_glyph": "assets/neon/glyphs/talmage_1924_p050_sun8_l03_7_ink.webp", "edt_glyph": "assets/neon/glyphs/talmage_1924_p050_sun8_l03_7_edt.webp", "stroke_names": "Tee (1st-pos, 1858 scale) [grammalogue: at]", "obs": "BLUE T (|) vertical, pos 1 (1858 scale)", "cands": "at", "chosen": "at", "conf": "high"}, {"num": "#8-#9", "ink_glyph": "assets/neon/glyphs/talmage_1924_p050_sun8_l03_8_9_ink.webp", "edt_glyph": "assets/neon/glyphs/talmage_1924_p050_sun8_l03_8_9_edt.webp", "stroke_names": "Longhand time notation (4 pm:)", "obs": "Longhand '4 pm:'", "cands": "4 pm:", "chosen": "4 pm:", "conf": "high"}]}, {"id": "talmage_1924_p050_tue10_l01", "collection": "talmage_1924_1932", "manuscript": "Apostle James E. Talmage Shorthand Pocket Diary (BYU, June 1924, p. 50)", "date_header": "Tuesday, June 10, 1924 (University of Utah Commencement)", "edition": "1858+ (Centenary Isaac Pitman Reporting Style)", "decoded_text": "Commencement exercises of U of U", "readable_highlight": "Commencement exercises of U of U", "confidence": "All words clear; corroborated by margin note 'Com. U of U'.", "web_img": "assets/neon/talmage_1924_p050_tue10_l01_web_3x.webp", "banded_img": "assets/neon/talmage_1924_p050_tue10_l01_crypto_6x_banded.webp", "proofs": [{"num": "#2", "ink_glyph": "assets/neon/glyphs/talmage_1924_p050_tue10_l01_2_ink.webp", "edt_glyph": "assets/neon/glyphs/talmage_1924_p050_tue10_l01_2_edt.webp", "stroke_names": "com- prefix dot + Em + En + circle-s + n-hook (halved: t)", "obs": "GOLD com- prefix dot + RED/BLUE M/N + S-circle + final hook", "cands": "Commencement (con/com + M+N+S+M+N+T)", "chosen": "Commencement", "conf": "high"}, {"num": "#4", "ink_glyph": "assets/neon/glyphs/talmage_1924_p050_tue10_l01_4_ink.webp", "edt_glyph": "assets/neon/glyphs/talmage_1924_p050_tue10_l01_4_edt.webp", "stroke_names": "Kay + circle-s + Ray + large circle-ses", "obs": "BLUE K (--) + GOLD S-circle + BLUE R_UP + LARGE GOLD SES-circle", "cands": "exercises (K+S+R+SES)", "chosen": "exercises", "conf": "high"}, {"num": "#6", "ink_glyph": "assets/neon/glyphs/talmage_1924_p050_tue10_l01_6_ink.webp", "edt_glyph": "assets/neon/glyphs/talmage_1924_p050_tue10_l01_6_edt.webp", "stroke_names": "1st-pos light oblique dash [grammalogue: of]", "obs": "GOLD light \\ dash, pos 1", "cands": "of", "chosen": "of", "conf": "high"}, {"num": "#7-#8", "ink_glyph": "assets/neon/glyphs/talmage_1924_p050_tue10_l01_7_8_ink.webp", "edt_glyph": "assets/neon/glyphs/talmage_1924_p050_tue10_l01_7_8_edt.webp", "stroke_names": "Longhand cursive (U of U)", "obs": "Longhand 'U of U'", "cands": "U of U", "chosen": "U of U", "conf": "high"}]}, {"id": "talmage_1927_p090_mon4_l04", "collection": "talmage_1924_1932", "manuscript": "Apostle James E. Talmage European Mission Pocket Diary (BYU, July 1927, p. 90)", "date_header": "Monday, July 4, 1927 (London: John R., Ralph J. Pugh, Wimbledon)", "edition": "1858+ (Centenary Isaac Pitman)", "decoded_text": "Wimbledon tennis tournament.", "readable_highlight": "John R. [in?] London ... guest [of?] Ralph J. Pugh, [in?] attending Wimbledon tennis tournament.", "confidence": "All words clear; matches Wimbledon Championships week (July 4, 1927 in London).", "web_img": "assets/neon/talmage_1927_p090_mon4_l04_web_3x.webp", "banded_img": "assets/neon/talmage_1927_p090_mon4_l04_crypto_6x_banded.webp", "proofs": [{"num": "#1", "ink_glyph": "assets/neon/glyphs/talmage_1927_p090_mon4_l04_1_ink.webp", "edt_glyph": "assets/neon/glyphs/talmage_1927_p090_mon4_l04_1_edt.webp", "stroke_names": "Longhand cursive (Wimbledon)", "obs": "Longhand cursive 'Wimbledon'", "cands": "Wimbledon", "chosen": "Wimbledon", "conf": "high"}, {"num": "#2a", "ink_glyph": "assets/neon/glyphs/talmage_1927_p090_mon4_l04_2a_ink.webp", "edt_glyph": "assets/neon/glyphs/talmage_1927_p090_mon4_l04_2a_edt.webp", "stroke_names": "Tee + 2nd-pos light dot + En + 3rd-pos light dot + circle-s", "obs": "BLUE T (|) + GOLD EH dot + BLUE N dish + GOLD IH dot + GOLD S-circle", "cands": "tennis (T+EH+N+IH+S)", "chosen": "tennis", "conf": "high"}, {"num": "#2b", "ink_glyph": "assets/neon/glyphs/talmage_1927_p090_mon4_l04_2b_ink.webp", "edt_glyph": "assets/neon/glyphs/talmage_1927_p090_mon4_l04_2b_edt.webp", "stroke_names": "Tee + Ar/Ray + En + Em (halved with n-hook: -ment)", "obs": "BLUE T (|) + R + N dish + M arch halved with N-hook (-ment)", "cands": "tournament (T+R+N+M+N+T)", "chosen": "tournament", "conf": "high"}, {"num": "#3", "ink_glyph": "assets/neon/glyphs/talmage_1927_p090_mon4_l04_3_ink.webp", "edt_glyph": "assets/neon/glyphs/talmage_1927_p090_mon4_l04_3_edt.webp", "stroke_names": "Pitman x-stop (baseline full stop)", "obs": "BLUE x cross on baseline", "cands": "full stop (.)", "chosen": ".", "conf": "high"}]}, {"id": "talmage_1924_p082_mon29_l01", "collection": "talmage_1924_1932", "manuscript": "Apostle James E. Talmage Shorthand Pocket Diary (BYU MSS 229 S1 B8 F2, Sept. 1924, p. 82)", "source_archive": "BYU Harold B. Lee Library (L. Tom Perry Special Collections)", "byu_item_id": "p15999coll20:58125", "byu_page_ptr": "58089", "source_url": "https://contentdm.lib.byu.edu/digital/collection/p15999coll20/id/58125", "rights": "Public Domain", "date_header": "Monday, September 29, 1924 (Quorum of the Twelve Quarterly Meeting)", "edition": "1858+ (Centenary Isaac Pitman Reporting Style)", "decoded_text": "Quarterly meeting of 12 [began?] [? B+M] at 9 [am]", "readable_highlight": "Quarterly meeting of 12 [began?] ... at 9 [am]", "confidence": "Core phrase ('Quarterly meeting of 12 ... at 9') clear and corroborated by Talmage's pencil margin note 'Qrtly of 12 - 9.30'; two mid-line contractions kept transparently marked.", "proofs": [{"num": "#1", "stroke_names": "Way-hook + Kay + Ar + Tee (halved) + El", "obs": "BLUE/MAGENTA KW+R+T+L compound outline", "cands": "Quarterly (K+W+R+T+R+L)", "chosen": "Quarterly", "conf": "high", "ink_glyph": "assets/neon/glyphs/talmage_1924_p082_mon29_l01_1_ink.webp", "edt_glyph": "assets/neon/glyphs/talmage_1924_p082_mon29_l01_1_edt.webp"}, {"num": "#2-#3", "stroke_names": "Em (halved: t) + final -ing dot", "obs": "RED/MAGENTA halved M arch + GOLD -ing dot", "cands": "meeting (M+T+ing)", "chosen": "meeting", "conf": "high", "ink_glyph": "assets/neon/glyphs/talmage_1924_p082_mon29_l01_2_3_ink.webp", "edt_glyph": "assets/neon/glyphs/talmage_1924_p082_mon29_l01_2_3_edt.webp"}, {"num": "#4", "stroke_names": "1st-pos light oblique dash [grammalogue: of]", "obs": "RED/GOLD light \\ dash, pos 1", "cands": "of", "chosen": "of", "conf": "high", "ink_glyph": "assets/neon/glyphs/talmage_1924_p082_mon29_l01_4_ink.webp", "edt_glyph": "assets/neon/glyphs/talmage_1924_p082_mon29_l01_4_edt.webp"}, {"num": "#5-#6", "stroke_names": "Longhand numeral (12)", "obs": "Longhand '12' (Quorum of the Twelve)", "cands": "12", "chosen": "12", "conf": "high", "ink_glyph": "assets/neon/glyphs/talmage_1924_p082_mon29_l01_5_6_ink.webp", "edt_glyph": "assets/neon/glyphs/talmage_1924_p082_mon29_l01_5_6_edt.webp"}, {"num": "#7", "stroke_names": "Bee + Kay + circle-s + En/El", "obs": "RED B (\\) + K (--) + GOLD S-circle + curved tail", "cands": "began (B+G+N)", "chosen": "[began?]", "conf": "med", "ink_glyph": "assets/neon/glyphs/talmage_1924_p082_mon29_l01_7_ink.webp", "edt_glyph": "assets/neon/glyphs/talmage_1924_p082_mon29_l01_7_edt.webp"}, {"num": "#8", "stroke_names": "Bee/Pee + Em + upward tick", "obs": "RED/MAGENTA B/P + M arch + tick", "cands": "Temple / session / morning [ambiguous]", "chosen": "[? B+M]", "conf": "low", "ink_glyph": "assets/neon/glyphs/talmage_1924_p082_mon29_l01_8_ink.webp", "edt_glyph": "assets/neon/glyphs/talmage_1924_p082_mon29_l01_8_edt.webp"}, {"num": "#10", "stroke_names": "Tee (1st-pos, 1858 scale) [grammalogue: at]", "obs": "MAGENTA T (|) vertical", "cands": "at", "chosen": "at", "conf": "high", "ink_glyph": "assets/neon/glyphs/talmage_1924_p082_mon29_l01_10_ink.webp", "edt_glyph": "assets/neon/glyphs/talmage_1924_p082_mon29_l01_10_edt.webp"}, {"num": "#11", "stroke_names": "Longhand numeral (9)", "obs": "Longhand '9' (followed by 'am' at right margin)", "cands": "9 [am]", "chosen": "9", "conf": "high", "ink_glyph": "assets/neon/glyphs/talmage_1924_p082_mon29_l01_11_ink.webp", "edt_glyph": "assets/neon/glyphs/talmage_1924_p082_mon29_l01_11_edt.webp"}], "web_img": "assets/neon/talmage_1924_p082_mon29_l01_web_3x.webp", "banded_img": "assets/neon/talmage_1924_p082_mon29_l01_crypto_6x_banded.webp"}, {"id": "talmage_1927_p072_sun1_l01", "collection": "talmage_1924_1932", "manuscript": "Apostle James E. Talmage European Mission Pocket Diary (BYU MSS 229 S1 B8 F3, May 1927, p. 72)", "source_archive": "BYU Harold B. Lee Library (L. Tom Perry Special Collections)", "byu_item_id": "p15999coll20:58602", "byu_page_ptr": "58478", "source_url": "https://contentdm.lib.byu.edu/digital/collection/p15999coll20/id/58602", "rights": "Public Domain", "date_header": "Sunday, May 1, 1927 (Belfast, Northern Ireland  -  European Mission Tour)", "edition": "1858+ (Centenary Isaac Pitman Reporting Style)", "decoded_text": "Arrived Belfast 8 am. [taken/stayed?] [to/in?] home of [Br. & Sis. McCaughrin.]", "readable_highlight": "Arrived Belfast 8 am. ... home of [Br. & Sis. McCaughrin.]", "confidence": "7 of 9 outlines clear; 'Arrived' shows vocalized a-dot + Ray + v-hook + ay-diphthong, and 'home' matches Talmage's Sept. 1932 diary outline.", "proofs": [{"num": "#1", "stroke_names": "1st-pos dot (a-) + Ray + v-hook (halved: d) + diphthong (ay)", "obs": "GOLD 1st-pos dot + BLUE/MAGENTA R_UP (/30) + RED v-hook + V diphthong below", "cands": "Arrived (A+R+AY+V+D)", "chosen": "Arrived", "conf": "high", "ink_glyph": "assets/neon/glyphs/talmage_1927_p072_sun1_l01_1_ink.webp", "edt_glyph": "assets/neon/glyphs/talmage_1927_p072_sun1_l01_1_edt.webp"}, {"num": "#2", "stroke_names": "Longhand cursive (Belfast)", "obs": "Longhand cursive 'Belfast'", "cands": "Belfast", "chosen": "Belfast", "conf": "high", "ink_glyph": "assets/neon/glyphs/talmage_1927_p072_sun1_l01_2_ink.webp", "edt_glyph": "assets/neon/glyphs/talmage_1927_p072_sun1_l01_2_edt.webp"}, {"num": "#4", "stroke_names": "Longhand numeral (8)", "obs": "Longhand '8'", "cands": "8", "chosen": "8", "conf": "high", "ink_glyph": "assets/neon/glyphs/talmage_1927_p072_sun1_l01_4_ink.webp", "edt_glyph": "assets/neon/glyphs/talmage_1927_p072_sun1_l01_4_edt.webp"}, {"num": "#5", "stroke_names": "Longhand cursive (am)", "obs": "Longhand 'am'", "cands": "am", "chosen": "am", "conf": "high", "ink_glyph": "assets/neon/glyphs/talmage_1927_p072_sun1_l01_5_ink.webp", "edt_glyph": "assets/neon/glyphs/talmage_1927_p072_sun1_l01_5_edt.webp"}, {"num": "#6", "stroke_names": "Pitman x-stop (baseline full stop)", "obs": "RED/MAGENTA x cross on baseline", "cands": "full stop (.)", "chosen": ".", "conf": "high", "ink_glyph": "assets/neon/glyphs/talmage_1927_p072_sun1_l01_6_ink.webp", "edt_glyph": "assets/neon/glyphs/talmage_1927_p072_sun1_l01_6_edt.webp"}, {"num": "#8", "stroke_names": "Tee + Kay + n-hook + vowel dots", "obs": "BLUE/RED T (|) + K (--) + final hook + GOLD dots", "cands": "taken, stayed, breakfast (T+K+N)", "chosen": "[taken/stayed?]", "conf": "med", "ink_glyph": "assets/neon/glyphs/talmage_1927_p072_sun1_l01_8_ink.webp", "edt_glyph": "assets/neon/glyphs/talmage_1927_p072_sun1_l01_8_edt.webp"}, {"num": "#9", "stroke_names": "Small horizontal curve (1st/2nd-pos)", "obs": "RED/MAGENTA short curved tick", "cands": "to, in, at", "chosen": "[to/in?]", "conf": "med", "ink_glyph": "assets/neon/glyphs/talmage_1927_p072_sun1_l01_9_ink.webp", "edt_glyph": "assets/neon/glyphs/talmage_1927_p072_sun1_l01_9_edt.webp"}, {"num": "#10", "stroke_names": "H-tick + Em + 2nd-pos dash (ow)", "obs": "RED/MAGENTA initial tick + M arch + vertical dash above", "cands": "home (H+OW+M)", "chosen": "home", "conf": "high", "ink_glyph": "assets/neon/glyphs/talmage_1927_p072_sun1_l01_10_ink.webp", "edt_glyph": "assets/neon/glyphs/talmage_1927_p072_sun1_l01_10_edt.webp"}, {"num": "#11", "stroke_names": "1st-pos light oblique dash [grammalogue: of]", "obs": "GOLD light \\ dash, pos 1", "cands": "of", "chosen": "of", "conf": "high", "ink_glyph": "assets/neon/glyphs/talmage_1927_p072_sun1_l01_11_ink.webp", "edt_glyph": "assets/neon/glyphs/talmage_1927_p072_sun1_l01_11_edt.webp"}], "web_img": "assets/neon/talmage_1927_p072_sun1_l01_web_3x.webp", "banded_img": "assets/neon/talmage_1927_p072_sun1_l01_crypto_6x_banded.webp"}, {"id": "talmage_1930_p055_thu19_l01", "collection": "talmage_1924_1932", "manuscript": "Apostle James E. Talmage Shorthand Pocket Diary (BYU MSS 229 S1 B8 F4, June 1930, p. 55)", "source_archive": "BYU Harold B. Lee Library (L. Tom Perry Special Collections)", "byu_item_id": "p15999coll20:58406", "byu_page_ptr": "58318", "source_url": "https://contentdm.lib.byu.edu/digital/collection/p15999coll20/id/58406", "rights": "Public Domain", "date_header": "Thursday, June 19, 1930 (Weekly Quorum of the Twelve Meeting)", "edition": "1858+ (Centenary Isaac Pitman Reporting Style)", "decoded_text": "[Attended?] meeting of 12 at 9 am", "readable_highlight": "[Attended?] meeting of 12 at 9 am", "confidence": "6 of 7 outlines clear; opening vertical stroke with final n-hook fits Talmage's usual diary opening '[Attended?] meeting of 12 at 9 am'.", "proofs": [{"num": "#1", "stroke_names": "Dee/Tee (heavy vertical with bottom hook)", "obs": "RED heavy vertical | with small bottom-left hook", "cands": "Attended (T+nd), Held", "chosen": "[Attended?]", "conf": "med", "ink_glyph": "assets/neon/glyphs/talmage_1930_p055_thu19_l01_1_ink.webp", "edt_glyph": "assets/neon/glyphs/talmage_1930_p055_thu19_l01_1_edt.webp"}, {"num": "#2-#3", "stroke_names": "Em (halved: t) + final -ing dash/dot", "obs": "BLUE/MAGENTA halved M arch + BLUE -ing dash", "cands": "meeting (M+T+ing)", "chosen": "meeting", "conf": "high", "ink_glyph": "assets/neon/glyphs/talmage_1930_p055_thu19_l01_2_3_ink.webp", "edt_glyph": "assets/neon/glyphs/talmage_1930_p055_thu19_l01_2_3_edt.webp"}, {"num": "#4", "stroke_names": "1st-pos light oblique dash [grammalogue: of]", "obs": "BLUE light oblique dash, pos 1", "cands": "of", "chosen": "of", "conf": "high", "ink_glyph": "assets/neon/glyphs/talmage_1930_p055_thu19_l01_4_ink.webp", "edt_glyph": "assets/neon/glyphs/talmage_1930_p055_thu19_l01_4_edt.webp"}, {"num": "#5", "stroke_names": "Longhand numeral (12)", "obs": "Longhand '12' (Quorum of the Twelve)", "cands": "12", "chosen": "12", "conf": "high", "ink_glyph": "assets/neon/glyphs/talmage_1930_p055_thu19_l01_5_ink.webp", "edt_glyph": "assets/neon/glyphs/talmage_1930_p055_thu19_l01_5_edt.webp"}, {"num": "#6", "stroke_names": "Tee (1st-pos, 1858 scale) [grammalogue: at]", "obs": "RED/MAGENTA vertical T (|)", "cands": "at", "chosen": "at", "conf": "high", "ink_glyph": "assets/neon/glyphs/talmage_1930_p055_thu19_l01_6_ink.webp", "edt_glyph": "assets/neon/glyphs/talmage_1930_p055_thu19_l01_6_edt.webp"}, {"num": "#7", "stroke_names": "Longhand numeral (9)", "obs": "Longhand '9'", "cands": "9", "chosen": "9", "conf": "high", "ink_glyph": "assets/neon/glyphs/talmage_1930_p055_thu19_l01_7_ink.webp", "edt_glyph": "assets/neon/glyphs/talmage_1930_p055_thu19_l01_7_edt.webp"}, {"num": "#8", "stroke_names": "Longhand cursive (am)", "obs": "Longhand 'am'", "cands": "am", "chosen": "am", "conf": "high", "ink_glyph": "assets/neon/glyphs/talmage_1930_p055_thu19_l01_8_ink.webp", "edt_glyph": "assets/neon/glyphs/talmage_1930_p055_thu19_l01_8_edt.webp"}], "web_img": "assets/neon/talmage_1930_p055_thu19_l01_web_3x.webp", "banded_img": "assets/neon/talmage_1930_p055_thu19_l01_crypto_6x_banded.webp"}, {"id": "talmage_1930_p110_sun28_l02", "collection": "talmage_1924_1932", "manuscript": "Apostle James E. Talmage Shorthand Pocket Diary (BYU MSS 229 S1 B8 F4, Dec. 1930, p. 110)", "source_archive": "BYU Harold B. Lee Library (L. Tom Perry Special Collections)", "byu_item_id": "p15999coll20:58406", "byu_page_ptr": "58373", "source_url": "https://contentdm.lib.byu.edu/digital/collection/p15999coll20/id/58406", "rights": "Public Domain", "date_header": "Sunday, December 28, 1930 (Handel's Messiah by the Tabernacle Choir)", "edition": "1858+ (Centenary Isaac Pitman Reporting Style)", "decoded_text": "was rendered [? S/Z] [? R/CH] by the Tabernacle Choir", "readable_highlight": "[Handel's Messiah] was rendered ... by the Tabernacle Choir", "confidence": "6 of 8 outlines clear (including 'Tabernacle', matching Talmage's Feb. & Sept. 1932 diaries identically, and 'Choir' with w-hook + diphthong); two short middle words kept marked.", "proofs": [{"num": "#1", "stroke_names": "Zee (2nd-pos heavy curve) [grammalogue: was]", "obs": "RED heavy ) curve on baseline", "cands": "was (Z pos 2)", "chosen": "was", "conf": "high", "ink_glyph": "assets/neon/glyphs/talmage_1930_p110_sun28_l02_1_ink.webp", "edt_glyph": "assets/neon/glyphs/talmage_1930_p110_sun28_l02_1_edt.webp"}, {"num": "#2", "stroke_names": "Ray + En + Dee [reporting contraction: rendered]", "obs": "BLUE R_UP (/30) + MAGENTA N dish + RED D (|)", "cands": "rendered (R+N+D)", "chosen": "rendered", "conf": "high", "ink_glyph": "assets/neon/glyphs/talmage_1930_p110_sun28_l02_2_ink.webp", "edt_glyph": "assets/neon/glyphs/talmage_1930_p110_sun28_l02_2_edt.webp"}, {"num": "#3", "stroke_names": "Small oval / large circle-s (pos 2-3)", "obs": "RED/GOLD small closed oval loop", "cands": "as, is, so, this [ambiguous]", "chosen": "[? S/Z]", "conf": "low", "ink_glyph": "assets/neon/glyphs/talmage_1930_p110_sun28_l02_3_ink.webp", "edt_glyph": "assets/neon/glyphs/talmage_1930_p110_sun28_l02_3_edt.webp"}, {"num": "#4", "stroke_names": "Hooked steep downward stroke (Ray/Chay/Ar)", "obs": "MAGENTA/BLUE hooked downward / stroke", "cands": "at, in, radio, afternoon [ambiguous]", "chosen": "[? R/CH]", "conf": "low", "ink_glyph": "assets/neon/glyphs/talmage_1930_p110_sun28_l02_4_ink.webp", "edt_glyph": "assets/neon/glyphs/talmage_1930_p110_sun28_l02_4_edt.webp"}, {"num": "#5", "stroke_names": "Bee (heavy \\60) + adjacent vowel/tick [grammalogue: by]", "obs": "RED heavy B (\\60) + small light tick at upper right", "cands": "by (B pos 1)", "chosen": "by", "conf": "high", "ink_glyph": "assets/neon/glyphs/talmage_1930_p110_sun28_l02_5_ink.webp", "edt_glyph": "assets/neon/glyphs/talmage_1930_p110_sun28_l02_5_edt.webp"}, {"num": "#6", "stroke_names": "2nd-pos heavy dot [1858+ grammalogue: the]", "obs": "GOLD heavy dot on baseline (1858+ scale)", "cands": "the", "chosen": "the", "conf": "high", "ink_glyph": "assets/neon/glyphs/talmage_1930_p110_sun28_l02_6_ink.webp", "edt_glyph": "assets/neon/glyphs/talmage_1930_p110_sun28_l02_6_edt.webp"}, {"num": "#7", "stroke_names": "Tee + Bee (r-hook) + En + Kay [pioneer contraction: Tabernacle]", "obs": "MAGENTA T (|) + RED BR (\\) + RED/MAGENTA N dish + BLUE K", "cands": "Tabernacle (T+B+R+N+K)", "chosen": "Tabernacle", "conf": "high", "ink_glyph": "assets/neon/glyphs/talmage_1930_p110_sun28_l02_7_ink.webp", "edt_glyph": "assets/neon/glyphs/talmage_1930_p110_sun28_l02_7_edt.webp"}, {"num": "#8", "stroke_names": "Way-hook + Kay + diphthong (ay/oy) underneath", "obs": "RED/BLUE W-hook + K (--) + RED diphthong V below", "cands": "Choir (K+W+AY+R)", "chosen": "Choir", "conf": "high", "ink_glyph": "assets/neon/glyphs/talmage_1930_p110_sun28_l02_8_ink.webp", "edt_glyph": "assets/neon/glyphs/talmage_1930_p110_sun28_l02_8_edt.webp"}], "web_img": "assets/neon/talmage_1930_p110_sun28_l02_web_3x.webp", "banded_img": "assets/neon/talmage_1930_p110_sun28_l02_crypto_6x_banded.webp"}, {"id": "talmage_1930_p110_wed31_l01", "collection": "talmage_1924_1932", "manuscript": "Apostle James E. Talmage Shorthand Pocket Diary (BYU MSS 229 S1 B8 F4, Dec. 1930, p. 110)", "source_archive": "BYU Harold B. Lee Library (L. Tom Perry Special Collections)", "byu_item_id": "p15999coll20:58406", "byu_page_ptr": "58373", "source_url": "https://contentdm.lib.byu.edu/digital/collection/p15999coll20/id/58406", "rights": "Public Domain", "date_header": "Wednesday, December 31, 1930 (Council Session Preceding B. H. Roberts Entry)", "edition": "1858+ (Centenary Isaac Pitman Reporting Style)", "decoded_text": "Council [in/at?] [? T+R+M] 9.30 to 1 o'clock.", "readable_highlight": "Council ... 9.30 to 1 o'clock.", "confidence": "Opening 'Council' and time span '9.30 to 1 o'clock.' clear (textbook Pitman 'o'clock' = o-dash over Kel); two short middle outlines kept marked.", "proofs": [{"num": "#1", "stroke_names": "Kay + circle-s + El + diphthong (ow/aw ^) above", "obs": "BLUE/MAGENTA K (--) + RED S-circle/L loop + RED ^ diphthong above", "cands": "Council (K+AW+N+S+L)", "chosen": "Council", "conf": "high", "ink_glyph": "assets/neon/glyphs/talmage_1930_p110_wed31_l01_1_ink.webp", "edt_glyph": "assets/neon/glyphs/talmage_1930_p110_wed31_l01_1_edt.webp"}, {"num": "#2", "stroke_names": "Small 1st-pos angled tick", "obs": "RED/MAGENTA tiny angle, pos 1", "cands": "of, at, in, from", "chosen": "[of/at?]", "conf": "med", "ink_glyph": "assets/neon/glyphs/talmage_1930_p110_wed31_l01_2_ink.webp", "edt_glyph": "assets/neon/glyphs/talmage_1930_p110_wed31_l01_2_edt.webp"}, {"num": "#3", "stroke_names": "Tee/Dee + Ray + Em/En compound", "obs": "RED/BLUE T/D + R_UP + M/N compound", "cands": "Temple / from / morning [ambiguous]", "chosen": "[? T+R+M]", "conf": "low", "ink_glyph": "assets/neon/glyphs/talmage_1930_p110_wed31_l01_3_ink.webp", "edt_glyph": "assets/neon/glyphs/talmage_1930_p110_wed31_l01_3_edt.webp"}, {"num": "#4-#5", "stroke_names": "Longhand time notation (9.30)", "obs": "Longhand '9.30'", "cands": "9.30", "chosen": "9.30", "conf": "high", "ink_glyph": "assets/neon/glyphs/talmage_1930_p110_wed31_l01_4_5_ink.webp", "edt_glyph": "assets/neon/glyphs/talmage_1930_p110_wed31_l01_4_5_edt.webp"}, {"num": "#6", "stroke_names": "2nd-pos light oblique dash [grammalogue: to]", "obs": "MAGENTA light \\ dash, pos 2-3", "cands": "to", "chosen": "to", "conf": "high", "ink_glyph": "assets/neon/glyphs/talmage_1930_p110_wed31_l01_6_ink.webp", "edt_glyph": "assets/neon/glyphs/talmage_1930_p110_wed31_l01_6_edt.webp"}, {"num": "#7", "stroke_names": "Longhand numeral (1)", "obs": "Longhand '1'", "cands": "1", "chosen": "1", "conf": "high", "ink_glyph": "assets/neon/glyphs/talmage_1930_p110_wed31_l01_7_ink.webp", "edt_glyph": "assets/neon/glyphs/talmage_1930_p110_wed31_l01_7_edt.webp"}, {"num": "#8", "stroke_names": "o-dash above Kay (l-hook) [textbook Pitman: o'clock]", "obs": "BLUE long K (--) with left hook + vertical dash above", "cands": "o'clock (o + K+L)", "chosen": "o'clock", "conf": "high", "ink_glyph": "assets/neon/glyphs/talmage_1930_p110_wed31_l01_8_ink.webp", "edt_glyph": "assets/neon/glyphs/talmage_1930_p110_wed31_l01_8_edt.webp"}, {"num": "#9", "stroke_names": "Pitman x-stop (baseline full stop)", "obs": "RED x cross on baseline", "cands": "full stop (.)", "chosen": ".", "conf": "high", "ink_glyph": "assets/neon/glyphs/talmage_1930_p110_wed31_l01_9_ink.webp", "edt_glyph": "assets/neon/glyphs/talmage_1930_p110_wed31_l01_9_edt.webp"}], "web_img": "assets/neon/talmage_1930_p110_wed31_l01_web_3x.webp", "banded_img": "assets/neon/talmage_1930_p110_wed31_l01_crypto_6x_banded.webp"}, {"id": "talmage_1932_p020_sun21_l01", "collection": "talmage_1924_1932", "manuscript": "Apostle James E. Talmage Shorthand Pocket Diary (BYU MSS 229 S1 B8 F5, Feb. 1932, p. 20)", "source_archive": "BYU Harold B. Lee Library (L. Tom Perry Special Collections)", "byu_item_id": "p15999coll20:58255", "byu_page_ptr": "58145", "source_url": "https://contentdm.lib.byu.edu/digital/collection/p15999coll20/id/58255", "rights": "Public Domain", "date_header": "Sunday, February 21, 1932 (Tabernacle Service  -  Elder B. H. Roberts)", "edition": "1858+ (Centenary Isaac Pitman Reporting Style)", "decoded_text": "At the Tabernacle; Elder B. H. Roberts", "readable_highlight": "At the Tabernacle; Elder B. H. Roberts", "confidence": "All 4 outlines clear; 'Tabernacle' and 'Elder' match Talmage's Sept. 18, 1932 David O. McKay entry stroke-for-stroke.", "proofs": [{"num": "#1", "stroke_names": "Tee (1st-pos) + upward tick-the [phraseogram: At the]", "obs": "RED/BLUE vertical T (|) + BLUE upward / tick", "cands": "At the (T + tick-the)", "chosen": "At the", "conf": "high", "ink_glyph": "assets/neon/glyphs/talmage_1932_p020_sun21_l01_1_ink.webp", "edt_glyph": "assets/neon/glyphs/talmage_1932_p020_sun21_l01_1_edt.webp"}, {"num": "#2", "stroke_names": "Tee + Bee (r-hook) + En + Kay [pioneer contraction: Tabernacle]", "obs": "RED/MAGENTA T (|) + BR (\\) + N dish + BLUE K", "cands": "Tabernacle (T+B+R+N+K)", "chosen": "Tabernacle;", "conf": "high", "ink_glyph": "assets/neon/glyphs/talmage_1932_p020_sun21_l01_2_ink.webp", "edt_glyph": "assets/neon/glyphs/talmage_1932_p020_sun21_l01_2_edt.webp"}, {"num": "#3", "stroke_names": "El + Dee (r-hook) [Centenary Pitman: Elder]", "obs": "BLUE upward curved L + RED heavy vertical D with left r-hook", "cands": "Elder (L+DR)", "chosen": "Elder", "conf": "high", "ink_glyph": "assets/neon/glyphs/talmage_1932_p020_sun21_l01_3_ink.webp", "edt_glyph": "assets/neon/glyphs/talmage_1932_p020_sun21_l01_3_edt.webp"}, {"num": "#4", "stroke_names": "Longhand cursive (B H Roberts)", "obs": "Longhand cursive 'B H Roberts'", "cands": "B. H. Roberts", "chosen": "B. H. Roberts", "conf": "high", "ink_glyph": "assets/neon/glyphs/talmage_1932_p020_sun21_l01_4_ink.webp", "edt_glyph": "assets/neon/glyphs/talmage_1932_p020_sun21_l01_4_edt.webp"}], "web_img": "assets/neon/talmage_1932_p020_sun21_l01_web_3x.webp", "banded_img": "assets/neon/talmage_1932_p020_sun21_l01_crypto_6x_banded.webp"}, {"id": "talmage_1932_p020_mon22_l02", "collection": "talmage_1924_1932", "manuscript": "Apostle James E. Talmage Shorthand Pocket Diary (BYU MSS 229 S1 B8 F5, Feb. 1932, p. 20)", "source_archive": "BYU Harold B. Lee Library (L. Tom Perry Special Collections)", "byu_item_id": "p15999coll20:58255", "byu_page_ptr": "58145", "source_url": "https://contentdm.lib.byu.edu/digital/collection/p15999coll20/id/58255", "rights": "Public Domain", "date_header": "Monday, February 22, 1932 (George Washington Bicentennial)", "edition": "1858+ (Centenary Isaac Pitman Reporting Style)", "decoded_text": "birth of Geo. Washington", "readable_highlight": "[Bicentennial of] birth of Geo. Washington", "confidence": "All 4 outlines clear; directly follows line 1 'Bicentennial' on the exact 200th anniversary of George Washington's birth (Feb. 22, 1732).", "proofs": [{"num": "#1", "stroke_names": "Bee + Ray + Ith", "obs": "RED heavy B (\\60) + BLUE R_UP (/30) + BLUE TH (() curve", "cands": "birth (B+R+TH)", "chosen": "birth", "conf": "high", "ink_glyph": "assets/neon/glyphs/talmage_1932_p020_mon22_l02_1_ink.webp", "edt_glyph": "assets/neon/glyphs/talmage_1932_p020_mon22_l02_1_edt.webp"}, {"num": "#2", "stroke_names": "1st-pos light oblique dash [grammalogue: of]", "obs": "GOLD light \\ dash, pos 1", "cands": "of", "chosen": "of", "conf": "high", "ink_glyph": "assets/neon/glyphs/talmage_1932_p020_mon22_l02_2_ink.webp", "edt_glyph": "assets/neon/glyphs/talmage_1932_p020_mon22_l02_2_edt.webp"}, {"num": "#3", "stroke_names": "Longhand abbreviation (Geo.)", "obs": "Longhand 'Geo.'", "cands": "Geo.", "chosen": "Geo.", "conf": "high", "ink_glyph": "assets/neon/glyphs/talmage_1932_p020_mon22_l02_3_ink.webp", "edt_glyph": "assets/neon/glyphs/talmage_1932_p020_mon22_l02_3_edt.webp"}, {"num": "#4", "stroke_names": "Longhand cursive (Washington)", "obs": "Longhand cursive 'Washington'", "cands": "Washington", "chosen": "Washington", "conf": "high", "ink_glyph": "assets/neon/glyphs/talmage_1932_p020_mon22_l02_4_ink.webp", "edt_glyph": "assets/neon/glyphs/talmage_1932_p020_mon22_l02_4_edt.webp"}], "web_img": "assets/neon/talmage_1932_p020_mon22_l02_web_3x.webp", "banded_img": "assets/neon/talmage_1932_p020_mon22_l02_crypto_6x_banded.webp"}, {"id": "talmage_1932_p080_sun18_l01", "collection": "talmage_1924_1932", "manuscript": "Apostle James E. Talmage Shorthand Pocket Diary (BYU MSS 229 S1 B8 F5, Sept. 1932, p. 80)", "source_archive": "BYU Harold B. Lee Library (L. Tom Perry Special Collections)", "byu_item_id": "p15999coll20:58255", "byu_page_ptr": "58205", "source_url": "https://contentdm.lib.byu.edu/digital/collection/p15999coll20/id/58255", "rights": "Public Domain", "date_header": "Sunday, September 18, 1932 (Tabernacle Service with Elder David O. McKay)", "edition": "1858+ (Centenary Isaac Pitman Reporting Style)", "decoded_text": "Speaker at Tabernacle today was Elder D. O. McKay.", "readable_highlight": "Speaker at Tabernacle today was Elder D. O. McKay.", "confidence": "All 6 shorthand outlines clear; directly precedes line 2 cursive 'D. O. McKay.' (Apostle and future Church President David O. McKay).", "proofs": [{"num": "#1", "stroke_names": "circle-s + Pee + Kay + final r-tick [reporting: Speaker]", "obs": "GOLD S-circle + RED/MAGENTA P (\\) + MAGENTA K (--)", "cands": "Speaker (S+P+K+R)", "chosen": "Speaker", "conf": "high", "ink_glyph": "assets/neon/glyphs/talmage_1932_p080_sun18_l01_1_ink.webp", "edt_glyph": "assets/neon/glyphs/talmage_1932_p080_sun18_l01_1_edt.webp"}, {"num": "#2", "stroke_names": "Tee (1st-pos, 1858 scale) [grammalogue: at]", "obs": "MAGENTA/RED vertical T (|)", "cands": "at", "chosen": "at", "conf": "high", "ink_glyph": "assets/neon/glyphs/talmage_1932_p080_sun18_l01_2_ink.webp", "edt_glyph": "assets/neon/glyphs/talmage_1932_p080_sun18_l01_2_edt.webp"}, {"num": "#3", "stroke_names": "Tee + Bee (r-hook) + En + Kay [pioneer contraction: Tabernacle]", "obs": "MAGENTA T (|) + RED BR (\\) + N dish + BLUE K", "cands": "Tabernacle (T+B+R+N+K)", "chosen": "Tabernacle", "conf": "high", "ink_glyph": "assets/neon/glyphs/talmage_1932_p080_sun18_l01_3_ink.webp", "edt_glyph": "assets/neon/glyphs/talmage_1932_p080_sun18_l01_3_edt.webp"}, {"num": "#4", "stroke_names": "to-tick (light slant) + Dee (heavy vertical) [Centenary Pitman: today]", "obs": "LIGHT downward slant tick ('to') joined to RED heavy vertical D ('day')", "cands": "today (to-tick + D)", "chosen": "today", "conf": "high", "ink_glyph": "assets/neon/glyphs/talmage_1932_p080_sun18_l01_4_ink.webp", "edt_glyph": "assets/neon/glyphs/talmage_1932_p080_sun18_l01_4_edt.webp"}, {"num": "#5", "stroke_names": "Zee (2nd-pos heavy curve) [grammalogue: was]", "obs": "RED heavy ) curve on baseline", "cands": "was (Z pos 2)", "chosen": "was", "conf": "high", "ink_glyph": "assets/neon/glyphs/talmage_1932_p080_sun18_l01_5_ink.webp", "edt_glyph": "assets/neon/glyphs/talmage_1932_p080_sun18_l01_5_edt.webp"}, {"num": "#6", "stroke_names": "El + Dee (r-hook) [Centenary Pitman: Elder]", "obs": "BLUE upward curved L + RED heavy vertical D with left r-hook", "cands": "Elder (L+DR)", "chosen": "Elder", "conf": "high", "ink_glyph": "assets/neon/glyphs/talmage_1932_p080_sun18_l01_6_ink.webp", "edt_glyph": "assets/neon/glyphs/talmage_1932_p080_sun18_l01_6_edt.webp"}], "web_img": "assets/neon/talmage_1932_p080_sun18_l01_web_3x.webp", "banded_img": "assets/neon/talmage_1932_p080_sun18_l01_crypto_6x_banded.webp"}, {"id": "talmage_1932_p080_sun18_l03", "collection": "talmage_1924_1932", "manuscript": "Apostle James E. Talmage Shorthand Pocket Diary (BYU MSS 229 S1 B8 F5, Sept. 1932, p. 80)", "source_archive": "BYU Harold B. Lee Library (L. Tom Perry Special Collections)", "byu_item_id": "p15999coll20:58255", "byu_page_ptr": "58205", "source_url": "https://contentdm.lib.byu.edu/digital/collection/p15999coll20/id/58255", "rights": "Public Domain", "date_header": "Sunday, September 18, 1932 (Tabernacle Attendance Count, Line 3)", "edition": "1858+ (Centenary Isaac Pitman Reporting Style)", "decoded_text": "[about?] 1100 present.", "readable_highlight": "[about?] 1100 present.", "confidence": "3 of 4 lexical tokens clear ('1100', 'present', '.'); opening quantifier stroke kept marked [about?]. (Outline #5 is the descender loop of 'y' from 'McKay.' on the line above.)", "proofs": [{"num": "#1", "stroke_names": "Bee/Pee + Tee/Em zigzag [reporting abbreviation]", "obs": "RED heavy zigzag stroke on baseline", "cands": "about, nearly, over", "chosen": "[about?]", "conf": "med", "ink_glyph": "assets/neon/glyphs/talmage_1932_p080_sun18_l03_1_ink.webp", "edt_glyph": "assets/neon/glyphs/talmage_1932_p080_sun18_l03_1_edt.webp"}, {"num": "#2-#4", "stroke_names": "Longhand numeral (1100)", "obs": "Longhand digits '1100'", "cands": "1100", "chosen": "1100", "conf": "high", "ink_glyph": "assets/neon/glyphs/talmage_1932_p080_sun18_l03_2_4_ink.webp", "edt_glyph": "assets/neon/glyphs/talmage_1932_p080_sun18_l03_2_4_edt.webp"}, {"num": "#6", "stroke_names": "Pee (r-hook) + circle-s + En (halved: t)", "obs": "RED/MAGENTA PR (\\) + GOLD S-circle + halved N (__)", "cands": "present (P+R+S+N+T)", "chosen": "present", "conf": "high", "ink_glyph": "assets/neon/glyphs/talmage_1932_p080_sun18_l03_6_ink.webp", "edt_glyph": "assets/neon/glyphs/talmage_1932_p080_sun18_l03_6_edt.webp"}, {"num": "#7", "stroke_names": "Pitman x-stop (baseline full stop)", "obs": "RED x cross on baseline", "cands": "full stop (.)", "chosen": ".", "conf": "high", "ink_glyph": "assets/neon/glyphs/talmage_1932_p080_sun18_l03_7_ink.webp", "edt_glyph": "assets/neon/glyphs/talmage_1932_p080_sun18_l03_7_edt.webp"}], "web_img": "assets/neon/talmage_1932_p080_sun18_l03_web_3x.webp", "banded_img": "assets/neon/talmage_1932_p080_sun18_l03_crypto_6x_banded.webp"}, {"id": "talmage_1932_p080_wed21_l01", "collection": "talmage_1924_1932", "manuscript": "Apostle James E. Talmage Shorthand Pocket Diary (BYU MSS 229 S1 B8 F5, Sept. 1932, p. 80)", "source_archive": "BYU Harold B. Lee Library (L. Tom Perry Special Collections)", "byu_item_id": "p15999coll20:58255", "byu_page_ptr": "58205", "source_url": "https://contentdm.lib.byu.edu/digital/collection/p15999coll20/id/58255", "rights": "Public Domain", "date_header": "Wednesday, September 21, 1932 (Apostle Talmage's 70th Birthday  -  'J.E.T. 70')", "edition": "1858+ (Centenary Isaac Pitman Reporting Style)", "decoded_text": "Birthday. [? W/R+V+D] [came?] [by/be?] [made/met?]", "readable_highlight": "Birthday. ... [J.E.T. 70  -  Talmage's final birthday before July 1933]", "confidence": "Opening 'Birthday.' clear and corroborated by Talmage's red-ink margin note 'J.E.T. 70' (born Sept. 21, 1862); unvocalized reporting-style continuation kept transparently marked.", "proofs": [{"num": "#1", "stroke_names": "Bee + Ray + Ith + Dee", "obs": "RED heavy B (\\60) + BLUE R_UP (/30) + RED/MAGENTA TH (() + RED heavy D (|)", "cands": "Birthday (B+R+TH+D)", "chosen": "Birthday", "conf": "high", "ink_glyph": "assets/neon/glyphs/talmage_1932_p080_wed21_l01_1_ink.webp", "edt_glyph": "assets/neon/glyphs/talmage_1932_p080_wed21_l01_1_edt.webp"}, {"num": "#2", "stroke_names": "Pitman x-stop (baseline full stop)", "obs": "RED/MAGENTA x cross on baseline", "cands": "full stop (.)", "chosen": ".", "conf": "high", "ink_glyph": "assets/neon/glyphs/talmage_1932_p080_wed21_l01_2_ink.webp", "edt_glyph": "assets/neon/glyphs/talmage_1932_p080_wed21_l01_2_edt.webp"}, {"num": "#3", "stroke_names": "Way/En + Ray + Vee/Dee", "obs": "RED/MAGENTA initial cup + BLUE R_UP (/30) + RED V/D downward curve", "cands": "received, arrived, worked [unvocalized]", "chosen": "[? W/R+V+D]", "conf": "low", "ink_glyph": "assets/neon/glyphs/talmage_1932_p080_wed21_l01_3_ink.webp", "edt_glyph": "assets/neon/glyphs/talmage_1932_p080_wed21_l01_3_edt.webp"}, {"num": "#4", "stroke_names": "Kay + Em + dot vowel", "obs": "BLUE K (--) + MAGENTA M arch + GOLD dot below", "cands": "came, company, morning (K+M)", "chosen": "[came?]", "conf": "med", "ink_glyph": "assets/neon/glyphs/talmage_1932_p080_wed21_l01_4_ink.webp", "edt_glyph": "assets/neon/glyphs/talmage_1932_p080_wed21_l01_4_edt.webp"}, {"num": "#5", "stroke_names": "Bee (heavy \\60) [grammalogue: by/be]", "obs": "RED heavy B (\\60)", "cands": "by, be", "chosen": "[by/be?]", "conf": "med", "ink_glyph": "assets/neon/glyphs/talmage_1932_p080_wed21_l01_5_ink.webp", "edt_glyph": "assets/neon/glyphs/talmage_1932_p080_wed21_l01_5_edt.webp"}, {"num": "#6", "stroke_names": "Em + Dee/Tee", "obs": "MAGENTA M arch + RED/MAGENTA D/T (|)", "cands": "made, met, mode (M+D/T)", "chosen": "[made/met?]", "conf": "low", "ink_glyph": "assets/neon/glyphs/talmage_1932_p080_wed21_l01_6_ink.webp", "edt_glyph": "assets/neon/glyphs/talmage_1932_p080_wed21_l01_6_edt.webp"}], "web_img": "assets/neon/talmage_1932_p080_wed21_l01_web_3x.webp", "banded_img": "assets/neon/talmage_1932_p080_wed21_l01_crypto_6x_banded.webp"}, {"id": "halliday_1850_p92_l05_fdrichards", "collection": "bullock_halliday", "manuscript": "George Halliday 1845-1854 British Mission Diary (BYU MSS 139 Folder 1, p. 92 / p190)", "source_archive": "BYU Harold B. Lee Library (L. Tom Perry Special Collections)", "byu_item_id": "p15999coll24:21698", "byu_page_ptr": "21666", "source_url": "https://contentdm.lib.byu.edu/digital/collection/p15999coll24/id/21698", "rights": "Public Domain", "date_header": "May 12, 1850 (Newport, Britain  -  Meeting Apostle Franklin D. Richards)", "edition": "1852 (Pre-1858 8th/9th Ed. Pitman: pos 1 = ee/ih/the, pos 2 = ay/eh/a)", "decoded_text": "the 12[th] of May I [sat/started?] [? F/W+N] at Newport [? CH/J] in [found?] with Brother F. D. Richards and", "readable_highlight": "the 12[th] of May I ... at Newport ... with Brother F. D. Richards and", "confidence": "11 of 16 tokens clear across 1850 vocalized Pitman and proper names ('12 of May', 'at Newport', 'with Brother F. D. Richards').", "proofs": [{"num": "#1", "stroke_names": "1st-pos heavy dot [1852 grammalogue: the]", "obs": "GOLD heavy dot, pos 1 (1852 scale)", "cands": "the", "chosen": "the", "conf": "high", "ink_glyph": "assets/neon/glyphs/halliday_1850_p92_l05_fdrichards_1_ink.webp", "edt_glyph": "assets/neon/glyphs/halliday_1850_p92_l05_fdrichards_1_edt.webp"}, {"num": "#2", "stroke_names": "Longhand numeral (12)", "obs": "Longhand '12'", "cands": "12 [12th]", "chosen": "12[th]", "conf": "high", "ink_glyph": "assets/neon/glyphs/halliday_1850_p92_l05_fdrichards_2_ink.webp", "edt_glyph": "assets/neon/glyphs/halliday_1850_p92_l05_fdrichards_2_edt.webp"}, {"num": "#3", "stroke_names": "1st-pos light oblique dash [grammalogue: of]", "obs": "RED/BLUE light \\ dash, pos 1", "cands": "of", "chosen": "of", "conf": "high", "ink_glyph": "assets/neon/glyphs/halliday_1850_p92_l05_fdrichards_3_ink.webp", "edt_glyph": "assets/neon/glyphs/halliday_1850_p92_l05_fdrichards_3_edt.webp"}, {"num": "#4-#5", "stroke_names": "Em + 2nd-pos heavy dot (ay)", "obs": "BLUE/MAGENTA M arch + GOLD 2nd-pos dot below", "cands": "May (M+EY)", "chosen": "May", "conf": "high", "ink_glyph": "assets/neon/glyphs/halliday_1850_p92_l05_fdrichards_4_5_ink.webp", "edt_glyph": "assets/neon/glyphs/halliday_1850_p92_l05_fdrichards_4_5_edt.webp"}, {"num": "#6", "stroke_names": "1st-pos diphthong (ay) [grammalogue: I]", "obs": "BLUE/MAGENTA V diphthong, pos 1", "cands": "I", "chosen": "I", "conf": "high", "ink_glyph": "assets/neon/glyphs/halliday_1850_p92_l05_fdrichards_6_ink.webp", "edt_glyph": "assets/neon/glyphs/halliday_1850_p92_l05_fdrichards_6_edt.webp"}, {"num": "#7", "stroke_names": "Tee + circle-s + 3rd-pos light dot (1852: ae)", "obs": "MAGENTA T (|) + RED final loop + GOLD 3rd-pos dot", "cands": "sat, started, set (S/T+AE)", "chosen": "[sat/started?]", "conf": "med", "ink_glyph": "assets/neon/glyphs/halliday_1850_p92_l05_fdrichards_7_ink.webp", "edt_glyph": "assets/neon/glyphs/halliday_1850_p92_l05_fdrichards_7_edt.webp"}, {"num": "#8-#10", "stroke_names": "Ef/Way + En compound (faint)", "obs": "BLUE downward curve + GOLD vowel marks", "cands": "for, went, down [faint/clipped]", "chosen": "[? F/W+N]", "conf": "low", "ink_glyph": "assets/neon/glyphs/halliday_1850_p92_l05_fdrichards_8_10_ink.webp", "edt_glyph": "assets/neon/glyphs/halliday_1850_p92_l05_fdrichards_8_10_edt.webp"}, {"num": "#11", "stroke_names": "3rd-pos light dot (1852: ae) + Tee [grammalogue: at]", "obs": "GOLD 3rd-pos dot at left + MAGENTA T (|)", "cands": "at (AE+T)", "chosen": "at", "conf": "high", "ink_glyph": "assets/neon/glyphs/halliday_1850_p92_l05_fdrichards_11_ink.webp", "edt_glyph": "assets/neon/glyphs/halliday_1850_p92_l05_fdrichards_11_edt.webp"}, {"num": "#13-#18", "stroke_names": "Longhand cursive (Newport)", "obs": "Longhand cursive 'Newport'", "cands": "Newport (Wales/Monmouthshire)", "chosen": "Newport", "conf": "high", "ink_glyph": "assets/neon/glyphs/halliday_1850_p92_l05_fdrichards_13_18_ink.webp", "edt_glyph": "assets/neon/glyphs/halliday_1850_p92_l05_fdrichards_13_18_edt.webp"}, {"num": "#19", "stroke_names": "Chay/Jay (/60 downward stroke)", "obs": "RED/MAGENTA /60 downward stroke", "cands": "which, where, each [ambiguous]", "chosen": "[? CH/J]", "conf": "low", "ink_glyph": "assets/neon/glyphs/halliday_1850_p92_l05_fdrichards_19_ink.webp", "edt_glyph": "assets/neon/glyphs/halliday_1850_p92_l05_fdrichards_19_edt.webp"}, {"num": "#20", "stroke_names": "En (1st-pos dish) [grammalogue: in]", "obs": "BLUE N dish, pos 1", "cands": "in", "chosen": "in", "conf": "high", "ink_glyph": "assets/neon/glyphs/halliday_1850_p92_l05_fdrichards_20_ink.webp", "edt_glyph": "assets/neon/glyphs/halliday_1850_p92_l05_fdrichards_20_edt.webp"}, {"num": "#21", "stroke_names": "Ef + En + vowel dots", "obs": "BLUE F (\\ curve) + N dish + GOLD dots", "cands": "found, evening, fine (F+N)", "chosen": "[found?]", "conf": "med", "ink_glyph": "assets/neon/glyphs/halliday_1850_p92_l05_fdrichards_21_ink.webp", "edt_glyph": "assets/neon/glyphs/halliday_1850_p92_l05_fdrichards_21_edt.webp"}, {"num": "#22", "stroke_names": "1st-pos Way semicircle [grammalogue: with/we]", "obs": "BLUE/MAGENTA open-right semicircle, pos 1", "cands": "with, we", "chosen": "with", "conf": "high", "ink_glyph": "assets/neon/glyphs/halliday_1850_p92_l05_fdrichards_22_ink.webp", "edt_glyph": "assets/neon/glyphs/halliday_1850_p92_l05_fdrichards_22_edt.webp"}, {"num": "#23", "stroke_names": "Bee (r-hook) + Ar/Thee [pioneer contraction: Brother]", "obs": "RED heavy BR (\\) with initial r-hook + final tick", "cands": "Brother (BR pioneer contraction)", "chosen": "Brother", "conf": "high", "ink_glyph": "assets/neon/glyphs/halliday_1850_p92_l05_fdrichards_23_ink.webp", "edt_glyph": "assets/neon/glyphs/halliday_1850_p92_l05_fdrichards_23_edt.webp"}, {"num": "#24-#28", "stroke_names": "Longhand cursive (F D Richards)", "obs": "Longhand cursive 'F D Richards' (Apostle Franklin D. Richards)", "cands": "F. D. Richards", "chosen": "F. D. Richards", "conf": "high", "ink_glyph": "assets/neon/glyphs/halliday_1850_p92_l05_fdrichards_24_28_ink.webp", "edt_glyph": "assets/neon/glyphs/halliday_1850_p92_l05_fdrichards_24_28_edt.webp"}, {"num": "#29", "stroke_names": "2nd-pos light dot [1852 grammalogue: and]", "obs": "GOLD light dot, pos 2 (1852 scale)", "cands": "and", "chosen": "and", "conf": "high", "ink_glyph": "assets/neon/glyphs/halliday_1850_p92_l05_fdrichards_29_ink.webp", "edt_glyph": "assets/neon/glyphs/halliday_1850_p92_l05_fdrichards_29_edt.webp"}], "web_img": "assets/neon/halliday_1850_p92_l05_fdrichards_web_3x.webp", "banded_img": "assets/neon/halliday_1850_p92_l05_fdrichards_crypto_6x_banded.webp"}, {"id": "halliday_1850_p92_l07_lsnow", "collection": "bullock_halliday", "manuscript": "George Halliday 1845-1854 British Mission Diary (BYU MSS 139 Folder 1, p. 92 / p190)", "source_archive": "BYU Harold B. Lee Library (L. Tom Perry Special Collections)", "byu_item_id": "p15999coll24:21698", "byu_page_ptr": "21666", "source_url": "https://contentdm.lib.byu.edu/digital/collection/p15999coll24/id/21698", "rights": "Public Domain", "date_header": "May 1850 (British Mission  -  Apostle Lorenzo Snow & Brother Richards)", "edition": "1852 (Pre-1858 8th/9th Ed. Pitman)", "decoded_text": "and Brother L. Snow [struck-through] Brother Richards [was?] [where/were?]", "readable_highlight": "and Brother L. Snow ... Brother Richards ...", "confidence": "Named Apostolic core ('and Brother L. Snow ... Brother Richards') clear; authorial strikeout in #8 and trailing curved strokes kept transparently marked.", "proofs": [{"num": "#1", "stroke_names": "2nd-pos light dot [1852 grammalogue: and]", "obs": "GOLD light dot, pos 2 (1852 scale)", "cands": "and", "chosen": "and", "conf": "high", "ink_glyph": "assets/neon/glyphs/halliday_1850_p92_l07_lsnow_1_ink.webp", "edt_glyph": "assets/neon/glyphs/halliday_1850_p92_l07_lsnow_1_edt.webp"}, {"num": "#2", "stroke_names": "Bee (r-hook) + Ar/Thee [pioneer contraction: Brother]", "obs": "RED heavy BR (\\) with initial r-hook + final tick", "cands": "Brother (BR pioneer contraction)", "chosen": "Brother", "conf": "high", "ink_glyph": "assets/neon/glyphs/halliday_1850_p92_l07_lsnow_2_ink.webp", "edt_glyph": "assets/neon/glyphs/halliday_1850_p92_l07_lsnow_2_edt.webp"}, {"num": "#3-#7", "stroke_names": "Longhand cursive (L Snow)", "obs": "Longhand cursive 'L Snow' (Apostle & future Prophet Lorenzo Snow)", "cands": "L. Snow", "chosen": "L. Snow", "conf": "high", "ink_glyph": "assets/neon/glyphs/halliday_1850_p92_l07_lsnow_3_7_ink.webp", "edt_glyph": "assets/neon/glyphs/halliday_1850_p92_l07_lsnow_3_7_edt.webp"}, {"num": "#8", "stroke_names": "Struck-through shorthand + Bee (r-hook) [Brother]", "obs": "Diagonal ink cancel across short outlines, followed by clear RED BR (\\) at right", "cands": "[struck-through] Brother", "chosen": "[struck-through] Brother", "conf": "high", "ink_glyph": "assets/neon/glyphs/halliday_1850_p92_l07_lsnow_8_ink.webp", "edt_glyph": "assets/neon/glyphs/halliday_1850_p92_l07_lsnow_8_edt.webp"}, {"num": "#9-#13", "stroke_names": "Longhand cursive (Richards)", "obs": "Longhand cursive 'Richards'", "cands": "Richards", "chosen": "Richards", "conf": "high", "ink_glyph": "assets/neon/glyphs/halliday_1850_p92_l07_lsnow_9_13_ink.webp", "edt_glyph": "assets/neon/glyphs/halliday_1850_p92_l07_lsnow_9_13_edt.webp"}, {"num": "#14", "stroke_names": "Zee/Ess (2nd-pos curve) [grammalogue: was/so]", "obs": "MAGENTA/BLUE ) curve, pos 2", "cands": "was, so", "chosen": "[was?]", "conf": "med", "ink_glyph": "assets/neon/glyphs/halliday_1850_p92_l07_lsnow_14_ink.webp", "edt_glyph": "assets/neon/glyphs/halliday_1850_p92_l07_lsnow_14_edt.webp"}, {"num": "#15", "stroke_names": "Way-hook + Ar (downward curve)", "obs": "BLUE/MAGENTA hooked ) curve", "cands": "where, were", "chosen": "[where/were?]", "conf": "med", "ink_glyph": "assets/neon/glyphs/halliday_1850_p92_l07_lsnow_15_ink.webp", "edt_glyph": "assets/neon/glyphs/halliday_1850_p92_l07_lsnow_15_edt.webp"}], "web_img": "assets/neon/halliday_1850_p92_l07_lsnow_web_3x.webp", "banded_img": "assets/neon/halliday_1850_p92_l07_lsnow_crypto_6x_banded.webp"}, {"id": "halliday_1850_p92_l21_redditch", "collection": "bullock_halliday", "manuscript": "George Halliday 1845-1854 British Mission Diary (BYU MSS 139 Folder 1, p. 92 / p190)", "source_archive": "BYU Harold B. Lee Library (L. Tom Perry Special Collections)", "byu_item_id": "p15999coll24:21698", "byu_page_ptr": "21666", "source_url": "https://contentdm.lib.byu.edu/digital/collection/p15999coll24/id/21698", "rights": "Public Domain", "date_header": "May 1850 (Redditch, Worcestershire  -  Preaching & Baptisms)", "edition": "1852 (Pre-1858 8th/9th Ed. Pitman: pos 1 = ee/ih/the, pos 2 = ay/eh/a)", "decoded_text": "to Redditch and where I preached in [? S+K+D] and a good time we had for [on/in?] I [? D+L+K] where was 2 or 3 [? S+D/P] there [were/to be?] Baptis[e]d", "readable_highlight": "to Redditch and where I preached ... and a good time we had ... where was 2 or 3 ... there [were?] Baptis[e]d", "confidence": "19 of 24 tokens clear in crisp vocalized 1850 Pitman (including 'preached' with 1852 1st-place ee-dot, 'good time we had', and '2 or 3 ... Baptised').", "proofs": [{"num": "#1", "stroke_names": "Longhand cursive (to)", "obs": "Longhand 'to'", "cands": "to", "chosen": "to", "conf": "high", "ink_glyph": "assets/neon/glyphs/halliday_1850_p92_l21_redditch_1_ink.webp", "edt_glyph": "assets/neon/glyphs/halliday_1850_p92_l21_redditch_1_edt.webp"}, {"num": "#2-#3", "stroke_names": "Longhand cursive (Redditch)", "obs": "Longhand cursive 'Redditch' (Worcestershire, England)", "cands": "Redditch", "chosen": "Redditch", "conf": "high", "ink_glyph": "assets/neon/glyphs/halliday_1850_p92_l21_redditch_2_3_ink.webp", "edt_glyph": "assets/neon/glyphs/halliday_1850_p92_l21_redditch_2_3_edt.webp"}, {"num": "#4", "stroke_names": "2nd-pos light dot [1852 grammalogue: and]", "obs": "GOLD light dot, pos 2 (1852 scale)", "cands": "and", "chosen": "and", "conf": "high", "ink_glyph": "assets/neon/glyphs/halliday_1850_p92_l21_redditch_4_ink.webp", "edt_glyph": "assets/neon/glyphs/halliday_1850_p92_l21_redditch_4_edt.webp"}, {"num": "#5", "stroke_names": "Way-hook + Ar [1852 grammalogue: where]", "obs": "BLUE/MAGENTA initial w-hook + Ar ) curve", "cands": "where (W+R)", "chosen": "where", "conf": "high", "ink_glyph": "assets/neon/glyphs/halliday_1850_p92_l21_redditch_5_ink.webp", "edt_glyph": "assets/neon/glyphs/halliday_1850_p92_l21_redditch_5_edt.webp"}, {"num": "#6", "stroke_names": "1st-pos diphthong (ay) [grammalogue: I]", "obs": "GOLD V diphthong, pos 1", "cands": "I", "chosen": "I", "conf": "high", "ink_glyph": "assets/neon/glyphs/halliday_1850_p92_l21_redditch_6_ink.webp", "edt_glyph": "assets/neon/glyphs/halliday_1850_p92_l21_redditch_6_edt.webp"}, {"num": "#7", "stroke_names": "Pee (r-hook) + 1st-pos heavy dot (1852: ee) + Chay", "obs": "BLUE/MAGENTA PR + GOLD 1st-pos heavy dot (IY in 1852) + CH (/60)", "cands": "preached, preach (P+R+IY+CH)", "chosen": "preached", "conf": "high", "ink_glyph": "assets/neon/glyphs/halliday_1850_p92_l21_redditch_7_ink.webp", "edt_glyph": "assets/neon/glyphs/halliday_1850_p92_l21_redditch_7_edt.webp"}, {"num": "#8", "stroke_names": "En (1st-pos dish) [grammalogue: in]", "obs": "RED/BLUE N dish, pos 1", "cands": "in", "chosen": "in", "conf": "high", "ink_glyph": "assets/neon/glyphs/halliday_1850_p92_l21_redditch_8_ink.webp", "edt_glyph": "assets/neon/glyphs/halliday_1850_p92_l21_redditch_8_edt.webp"}, {"num": "#9", "stroke_names": "circle-s + Kay + Dee/Tee + vowel marks", "obs": "RED S-circle + BLUE K (--) + RED D/T (|) + GOLD dots", "cands": "street / school / chapel [ambiguous S+K+D]", "chosen": "[? S+K+D]", "conf": "low", "ink_glyph": "assets/neon/glyphs/halliday_1850_p92_l21_redditch_9_ink.webp", "edt_glyph": "assets/neon/glyphs/halliday_1850_p92_l21_redditch_9_edt.webp"}, {"num": "#10", "stroke_names": "2nd-pos light dot [1852 grammalogue: and]", "obs": "GOLD light dot, pos 2 (1852 scale)", "cands": "and", "chosen": "and", "conf": "high", "ink_glyph": "assets/neon/glyphs/halliday_1850_p92_l21_redditch_10_ink.webp", "edt_glyph": "assets/neon/glyphs/halliday_1850_p92_l21_redditch_10_edt.webp"}, {"num": "#11", "stroke_names": "2nd-pos heavy dot [1852 grammalogue: a]", "obs": "RED heavy dot, pos 2 (1852 scale)", "cands": "a", "chosen": "a", "conf": "high", "ink_glyph": "assets/neon/glyphs/halliday_1850_p92_l21_redditch_11_ink.webp", "edt_glyph": "assets/neon/glyphs/halliday_1850_p92_l21_redditch_11_edt.webp"}, {"num": "#12", "stroke_names": "Gay (2nd-pos heavy --) [1852 grammalogue: good]", "obs": "RED heavy G (--) on baseline", "cands": "good (G pos 2)", "chosen": "good", "conf": "high", "ink_glyph": "assets/neon/glyphs/halliday_1850_p92_l21_redditch_12_ink.webp", "edt_glyph": "assets/neon/glyphs/halliday_1850_p92_l21_redditch_12_edt.webp"}, {"num": "#13-#14", "stroke_names": "Tee + Em + 1st-pos diphthong (ay)", "obs": "MAGENTA T (|) + M arch + RED/BLUE V diphthong above", "cands": "time (T+AY+M)", "chosen": "time", "conf": "high", "ink_glyph": "assets/neon/glyphs/halliday_1850_p92_l21_redditch_13_14_ink.webp", "edt_glyph": "assets/neon/glyphs/halliday_1850_p92_l21_redditch_13_14_edt.webp"}, {"num": "#15", "stroke_names": "1st-pos Way semicircle [grammalogue: we]", "obs": "GOLD open-right semicircle, pos 1", "cands": "we, with", "chosen": "we", "conf": "high", "ink_glyph": "assets/neon/glyphs/halliday_1850_p92_l21_redditch_15_ink.webp", "edt_glyph": "assets/neon/glyphs/halliday_1850_p92_l21_redditch_15_edt.webp"}, {"num": "#16", "stroke_names": "3rd-pos light dot (1852: ae) + Dee", "obs": "GOLD 3rd-pos dot at left + RED heavy D (|)", "cands": "had (AE+D)", "chosen": "had", "conf": "high", "ink_glyph": "assets/neon/glyphs/halliday_1850_p92_l21_redditch_16_ink.webp", "edt_glyph": "assets/neon/glyphs/halliday_1850_p92_l21_redditch_16_edt.webp"}, {"num": "#17", "stroke_names": "Ef (2nd-pos light \\ curve) [grammalogue: for]", "obs": "BLUE/MAGENTA F (\\ curve)", "cands": "for", "chosen": "for", "conf": "high", "ink_glyph": "assets/neon/glyphs/halliday_1850_p92_l21_redditch_17_ink.webp", "edt_glyph": "assets/neon/glyphs/halliday_1850_p92_l21_redditch_17_edt.webp"}, {"num": "#18", "stroke_names": "En (2nd-pos dish)", "obs": "BLUE/MAGENTA N dish", "cands": "on, in, no", "chosen": "[on/in?]", "conf": "med", "ink_glyph": "assets/neon/glyphs/halliday_1850_p92_l21_redditch_18_ink.webp", "edt_glyph": "assets/neon/glyphs/halliday_1850_p92_l21_redditch_18_edt.webp"}, {"num": "#19", "stroke_names": "1st-pos diphthong (ay) [grammalogue: I]", "obs": "RED/BLUE V diphthong, pos 1", "cands": "I", "chosen": "I", "conf": "high", "ink_glyph": "assets/neon/glyphs/halliday_1850_p92_l21_redditch_19_ink.webp", "edt_glyph": "assets/neon/glyphs/halliday_1850_p92_l21_redditch_19_edt.webp"}, {"num": "#20", "stroke_names": "Dee + bottom hook + Kay", "obs": "RED heavy D (|) with bottom hook + BLUE K (--)", "cands": "took, told, talk, left [ambiguous]", "chosen": "[? D+L+K]", "conf": "low", "ink_glyph": "assets/neon/glyphs/halliday_1850_p92_l21_redditch_20_ink.webp", "edt_glyph": "assets/neon/glyphs/halliday_1850_p92_l21_redditch_20_edt.webp"}, {"num": "#21", "stroke_names": "Way-hook + Ar [1852 grammalogue: where]", "obs": "BLUE/MAGENTA initial w-hook + Ar ) curve", "cands": "where", "chosen": "where", "conf": "high", "ink_glyph": "assets/neon/glyphs/halliday_1850_p92_l21_redditch_21_ink.webp", "edt_glyph": "assets/neon/glyphs/halliday_1850_p92_l21_redditch_21_edt.webp"}, {"num": "#22", "stroke_names": "Zee (2nd-pos heavy curve) [grammalogue: was]", "obs": "RED heavy ) curve on baseline", "cands": "was (Z pos 2)", "chosen": "was", "conf": "high", "ink_glyph": "assets/neon/glyphs/halliday_1850_p92_l21_redditch_22_ink.webp", "edt_glyph": "assets/neon/glyphs/halliday_1850_p92_l21_redditch_22_edt.webp"}, {"num": "#23-#25", "stroke_names": "Longhand numerals & word (2 or 3)", "obs": "Longhand '2 or 3'", "cands": "2 or 3", "chosen": "2 or 3", "conf": "high", "ink_glyph": "assets/neon/glyphs/halliday_1850_p92_l21_redditch_23_25_ink.webp", "edt_glyph": "assets/neon/glyphs/halliday_1850_p92_l21_redditch_23_25_edt.webp"}, {"num": "#26", "stroke_names": "circle-s + Dee/Pee (vertical)", "obs": "GOLD/BLUE initial S-circle + RED heavy vertical D/P", "cands": "souls, persons, days [ambiguous S+D/P]", "chosen": "[? S+D/P]", "conf": "low", "ink_glyph": "assets/neon/glyphs/halliday_1850_p92_l21_redditch_26_ink.webp", "edt_glyph": "assets/neon/glyphs/halliday_1850_p92_l21_redditch_26_edt.webp"}, {"num": "#27", "stroke_names": "Thee (heavy vertical curve) + 2nd-pos dot (eh)", "obs": "RED heavy DH (() curve + GOLD 2nd-pos dot inside", "cands": "there (DH+EH+R)", "chosen": "there", "conf": "high", "ink_glyph": "assets/neon/glyphs/halliday_1850_p92_l21_redditch_27_ink.webp", "edt_glyph": "assets/neon/glyphs/halliday_1850_p92_l21_redditch_27_edt.webp"}, {"num": "#28", "stroke_names": "Way-hook + Pee/Bee (\\60)", "obs": "RED/MAGENTA hooked \\60 stroke", "cands": "were, to be, will be", "chosen": "[were/to be?]", "conf": "med", "ink_glyph": "assets/neon/glyphs/halliday_1850_p92_l21_redditch_28_ink.webp", "edt_glyph": "assets/neon/glyphs/halliday_1850_p92_l21_redditch_28_edt.webp"}, {"num": "#29-#33", "stroke_names": "Longhand cursive (Baptis[e]d)", "obs": "Longhand cursive 'Baptis[e]d'", "cands": "Baptis[e]d", "chosen": "Baptis[e]d", "conf": "high", "ink_glyph": "assets/neon/glyphs/halliday_1850_p92_l21_redditch_29_33_ink.webp", "edt_glyph": "assets/neon/glyphs/halliday_1850_p92_l21_redditch_29_33_edt.webp"}], "web_img": "assets/neon/halliday_1850_p92_l21_redditch_web_3x.webp", "banded_img": "assets/neon/halliday_1850_p92_l21_redditch_crypto_6x_banded.webp"}, {"id": "bullock_1858_p055_l11", "collection": "bullock_halliday", "manuscript": "Thomas Bullock Mormon Trail Journal (BYU Vault MSS 772 S2 F5 I4, May 27, 1858, p. 55)", "source_archive": "BYU Harold B. Lee Library (L. Tom Perry Special Collections)", "byu_item_id": "p15999coll31:20516", "byu_page_ptr": "20480", "source_url": "https://contentdm.lib.byu.edu/digital/collection/p15999coll31/id/20516", "rights": "Public Domain", "date_header": "Thursday, May 27, 1858 (Utah War  -  Letter from President Brigham Young)", "edition": "1852 (9th Ed. Pitman Grammalogues Interleaved with Pioneer Longhand)", "decoded_text": "bro't a letter from Pres't Young to the returng missionaries (see the copy I got", "readable_highlight": "bro't a letter from Pres't Young to the returng missionaries (see the copy I got", "confidence": "All 16 outlines clear (6 textbook 1852 Pitman grammalogues: 'a', 'from', 'to', 'the', 'the', 'I': interleaved with clerk Thomas Bullock's longhand).", "proofs": [{"num": "#1", "stroke_names": "Longhand abbreviation (bro't)", "obs": "Longhand 'bro^t' (brought)", "cands": "bro't", "chosen": "bro't", "conf": "high", "ink_glyph": "assets/neon/glyphs/bullock_1858_p055_l11_1_ink.webp", "edt_glyph": "assets/neon/glyphs/bullock_1858_p055_l11_1_edt.webp"}, {"num": "#2", "stroke_names": "2nd-pos heavy dot [1852 grammalogue: a]", "obs": "GOLD heavy dot, pos 2 (1852 scale)", "cands": "a", "chosen": "a", "conf": "high", "ink_glyph": "assets/neon/glyphs/bullock_1858_p055_l11_2_ink.webp", "edt_glyph": "assets/neon/glyphs/bullock_1858_p055_l11_2_edt.webp"}, {"num": "#3", "stroke_names": "Longhand cursive (letter)", "obs": "Longhand 'letter'", "cands": "letter", "chosen": "letter", "conf": "high", "ink_glyph": "assets/neon/glyphs/bullock_1858_p055_l11_3_ink.webp", "edt_glyph": "assets/neon/glyphs/bullock_1858_p055_l11_3_edt.webp"}, {"num": "#4", "stroke_names": "Ef (r-hook, 2nd-pos) [1852 grammalogue: from]", "obs": "RED/BLUE FR initial r-hook downward curve", "cands": "from (FR pos 2)", "chosen": "from", "conf": "high", "ink_glyph": "assets/neon/glyphs/bullock_1858_p055_l11_4_ink.webp", "edt_glyph": "assets/neon/glyphs/bullock_1858_p055_l11_4_edt.webp"}, {"num": "#5", "stroke_names": "Longhand abbreviation (Pres't)", "obs": "Longhand 'Pres^t' (President)", "cands": "Pres't", "chosen": "Pres't", "conf": "high", "ink_glyph": "assets/neon/glyphs/bullock_1858_p055_l11_5_ink.webp", "edt_glyph": "assets/neon/glyphs/bullock_1858_p055_l11_5_edt.webp"}, {"num": "#6", "stroke_names": "Longhand cursive (Young)", "obs": "Longhand 'Young' (President Brigham Young)", "cands": "Young", "chosen": "Young", "conf": "high", "ink_glyph": "assets/neon/glyphs/bullock_1858_p055_l11_6_ink.webp", "edt_glyph": "assets/neon/glyphs/bullock_1858_p055_l11_6_edt.webp"}, {"num": "#7", "stroke_names": "2nd-pos light oblique dash [grammalogue: to]", "obs": "GOLD light \\ dash, pos 2", "cands": "to", "chosen": "to", "conf": "high", "ink_glyph": "assets/neon/glyphs/bullock_1858_p055_l11_7_ink.webp", "edt_glyph": "assets/neon/glyphs/bullock_1858_p055_l11_7_edt.webp"}, {"num": "#8", "stroke_names": "1st-pos heavy dot [1852 grammalogue: the]", "obs": "GOLD heavy dot, pos 1 (1852 scale)", "cands": "the", "chosen": "the", "conf": "high", "ink_glyph": "assets/neon/glyphs/bullock_1858_p055_l11_8_ink.webp", "edt_glyph": "assets/neon/glyphs/bullock_1858_p055_l11_8_edt.webp"}, {"num": "#9", "stroke_names": "Longhand abbreviation (returng)", "obs": "Longhand 'returng' (returning)", "cands": "returng", "chosen": "returng", "conf": "high", "ink_glyph": "assets/neon/glyphs/bullock_1858_p055_l11_9_ink.webp", "edt_glyph": "assets/neon/glyphs/bullock_1858_p055_l11_9_edt.webp"}, {"num": "#10", "stroke_names": "Longhand cursive (missionaries)", "obs": "Longhand 'missionaries'", "cands": "missionaries", "chosen": "missionaries", "conf": "high", "ink_glyph": "assets/neon/glyphs/bullock_1858_p055_l11_10_ink.webp", "edt_glyph": "assets/neon/glyphs/bullock_1858_p055_l11_10_edt.webp"}, {"num": "#11-#12", "stroke_names": "Parenthesis + Longhand cursive ((see)", "obs": "Longhand '(see'", "cands": "(see", "chosen": "(see", "conf": "high", "ink_glyph": "assets/neon/glyphs/bullock_1858_p055_l11_11_12_ink.webp", "edt_glyph": "assets/neon/glyphs/bullock_1858_p055_l11_11_12_edt.webp"}, {"num": "#13", "stroke_names": "1st-pos heavy dot [1852 grammalogue: the]", "obs": "GOLD heavy dot, pos 1 (1852 scale)", "cands": "the", "chosen": "the", "conf": "high", "ink_glyph": "assets/neon/glyphs/bullock_1858_p055_l11_13_ink.webp", "edt_glyph": "assets/neon/glyphs/bullock_1858_p055_l11_13_edt.webp"}, {"num": "#14-#15", "stroke_names": "Longhand cursive (copy)", "obs": "Longhand 'copy'", "cands": "copy", "chosen": "copy", "conf": "high", "ink_glyph": "assets/neon/glyphs/bullock_1858_p055_l11_14_15_ink.webp", "edt_glyph": "assets/neon/glyphs/bullock_1858_p055_l11_14_15_edt.webp"}, {"num": "#16", "stroke_names": "1st-pos diphthong (ay) [grammalogue: I]", "obs": "GOLD V diphthong, pos 1", "cands": "I", "chosen": "I", "conf": "high", "ink_glyph": "assets/neon/glyphs/bullock_1858_p055_l11_16_ink.webp", "edt_glyph": "assets/neon/glyphs/bullock_1858_p055_l11_16_edt.webp"}, {"num": "#17", "stroke_names": "Longhand cursive (got)", "obs": "Longhand 'got'", "cands": "got", "chosen": "got", "conf": "high", "ink_glyph": "assets/neon/glyphs/bullock_1858_p055_l11_17_ink.webp", "edt_glyph": "assets/neon/glyphs/bullock_1858_p055_l11_17_edt.webp"}], "web_img": "assets/neon/bullock_1858_p055_l11_web_3x.webp", "banded_img": "assets/neon/bullock_1858_p055_l11_crypto_6x_banded.webp"}, {"id": "bullock_1858_p055_l16", "collection": "bullock_halliday", "manuscript": "Thomas Bullock Mormon Trail Journal (BYU Vault MSS 772 S2 F5 I4, May 27, 1858, p. 55)", "source_archive": "BYU Harold B. Lee Library (L. Tom Perry Special Collections)", "byu_item_id": "p15999coll31:20516", "byu_page_ptr": "20480", "source_url": "https://contentdm.lib.byu.edu/digital/collection/p15999coll31/id/20516", "rights": "Public Domain", "date_header": "Thursday, May 27, 1858 (Utah War  -  Governor Alfred Cumming's Pledge)", "edition": "1852 (9th Ed. Pitman Grammalogues Interleaved with Pioneer Longhand)", "decoded_text": "Gov Cumming appears to be our warm friend and has pledged himself in", "readable_highlight": "Gov Cumming appears to be our warm friend and has pledged himself in", "confidence": "All 13 tokens clear (5 textbook 1852 Pitman grammalogues: 'to', 'be', 'and', 'has', 'in': interleaved with Bullock's account of Utah War diplomacy).", "proofs": [{"num": "#1", "stroke_names": "Longhand abbreviation (Gov)", "obs": "Longhand 'Gov' (Governor Alfred Cumming)", "cands": "Gov", "chosen": "Gov", "conf": "high", "ink_glyph": "assets/neon/glyphs/bullock_1858_p055_l16_1_ink.webp", "edt_glyph": "assets/neon/glyphs/bullock_1858_p055_l16_1_edt.webp"}, {"num": "#2", "stroke_names": "Longhand cursive (Cumming)", "obs": "Longhand 'Cumming'", "cands": "Cumming", "chosen": "Cumming", "conf": "high", "ink_glyph": "assets/neon/glyphs/bullock_1858_p055_l16_2_ink.webp", "edt_glyph": "assets/neon/glyphs/bullock_1858_p055_l16_2_edt.webp"}, {"num": "#3", "stroke_names": "Longhand cursive (appears)", "obs": "Longhand 'appears'", "cands": "appears", "chosen": "appears", "conf": "high", "ink_glyph": "assets/neon/glyphs/bullock_1858_p055_l16_3_ink.webp", "edt_glyph": "assets/neon/glyphs/bullock_1858_p055_l16_3_edt.webp"}, {"num": "#4", "stroke_names": "2nd-pos light oblique dash [grammalogue: to]", "obs": "GOLD light \\ dash, pos 2", "cands": "to", "chosen": "to", "conf": "high", "ink_glyph": "assets/neon/glyphs/bullock_1858_p055_l16_4_ink.webp", "edt_glyph": "assets/neon/glyphs/bullock_1858_p055_l16_4_edt.webp"}, {"num": "#5", "stroke_names": "Bee (2nd-pos \\60) [grammalogue: be]", "obs": "MAGENTA B (\\60) on baseline", "cands": "be (B pos 2)", "chosen": "be", "conf": "high", "ink_glyph": "assets/neon/glyphs/bullock_1858_p055_l16_5_ink.webp", "edt_glyph": "assets/neon/glyphs/bullock_1858_p055_l16_5_edt.webp"}, {"num": "#6", "stroke_names": "Longhand cursive (our)", "obs": "Longhand 'our'", "cands": "our", "chosen": "our", "conf": "high", "ink_glyph": "assets/neon/glyphs/bullock_1858_p055_l16_6_ink.webp", "edt_glyph": "assets/neon/glyphs/bullock_1858_p055_l16_6_edt.webp"}, {"num": "#7-#8", "stroke_names": "Longhand cursive (warm)", "obs": "Longhand 'warm'", "cands": "warm", "chosen": "warm", "conf": "high", "ink_glyph": "assets/neon/glyphs/bullock_1858_p055_l16_7_8_ink.webp", "edt_glyph": "assets/neon/glyphs/bullock_1858_p055_l16_7_8_edt.webp"}, {"num": "#9", "stroke_names": "Longhand cursive (friend)", "obs": "Longhand 'friend'", "cands": "friend", "chosen": "friend", "conf": "high", "ink_glyph": "assets/neon/glyphs/bullock_1858_p055_l16_9_ink.webp", "edt_glyph": "assets/neon/glyphs/bullock_1858_p055_l16_9_edt.webp"}, {"num": "#10", "stroke_names": "2nd-pos light dot [1852 grammalogue: and]", "obs": "GOLD light dot, pos 2 (1852 scale)", "cands": "and", "chosen": "and", "conf": "high", "ink_glyph": "assets/neon/glyphs/bullock_1858_p055_l16_10_ink.webp", "edt_glyph": "assets/neon/glyphs/bullock_1858_p055_l16_10_edt.webp"}, {"num": "#11", "stroke_names": "2nd-pos small circle-s [grammalogue: has/as]", "obs": "GOLD small circle-s on baseline", "cands": "has, as", "chosen": "has", "conf": "high", "ink_glyph": "assets/neon/glyphs/bullock_1858_p055_l16_11_ink.webp", "edt_glyph": "assets/neon/glyphs/bullock_1858_p055_l16_11_edt.webp"}, {"num": "#12", "stroke_names": "Longhand cursive (pledged)", "obs": "Longhand 'pledged'", "cands": "pledged", "chosen": "pledged", "conf": "high", "ink_glyph": "assets/neon/glyphs/bullock_1858_p055_l16_12_ink.webp", "edt_glyph": "assets/neon/glyphs/bullock_1858_p055_l16_12_edt.webp"}, {"num": "#13", "stroke_names": "Longhand cursive (himself)", "obs": "Longhand 'himself'", "cands": "himself", "chosen": "himself", "conf": "high", "ink_glyph": "assets/neon/glyphs/bullock_1858_p055_l16_13_ink.webp", "edt_glyph": "assets/neon/glyphs/bullock_1858_p055_l16_13_edt.webp"}, {"num": "#14", "stroke_names": "En (1st-pos dish) [grammalogue: in]", "obs": "RED/MAGENTA N dish, pos 1", "cands": "in", "chosen": "in", "conf": "high", "ink_glyph": "assets/neon/glyphs/bullock_1858_p055_l16_14_ink.webp", "edt_glyph": "assets/neon/glyphs/bullock_1858_p055_l16_14_edt.webp"}], "web_img": "assets/neon/bullock_1858_p055_l16_web_3x.webp", "banded_img": "assets/neon/bullock_1858_p055_l16_crypto_6x_banded.webp"}]};
    const mount = document.getElementById("neon-cards-mount");
    const ctxBox = document.getElementById("neon-context-box");
    const tabs = document.querySelectorAll(".neon-tab");
    if (!mount || !ctxBox) return;

    function esc(s) {
      return String(s == null ? "" : s)
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;")
        .replace(/"/g, "&quot;");
    }

    function renderPhase2(collection) {
      const orderBoost = {
        talmage_1932_p020_sun21_l01: 0,
        talmage_1932_p080_sun18_l01: 1,
        talmage_1930_p110_sun28_l02: 2,
        talmage_1927_p090_mon4_l04: 3,
        talmage_1924_p082_mon29_l01: 4,
        talmage_1930_p055_thu19_l01: 5,
        talmage_1932_p080_wed21_l01: 6,
        talmage_1924_p050_tue10_l01: 7,
        talmage_1924_p050_sun8_l03: 8,
        talmage_1927_p072_sun1_l01: 9,
        talmage_1930_p110_wed31_l01: 10,
        talmage_1932_p020_mon22_l02: 11,
        talmage_1932_p080_sun18_l03: 12,
        bullock_1858_p055_l11: 0,
        bullock_1858_p055_l16: 1,
        halliday_1850_p92_l05_fdrichards: 2,
        halliday_1850_p92_l07_lsnow: 3,
        halliday_1850_p92_l21_redditch: 4,
        byu_job_smith_1853_p007_l14: 0,
        byu_job_smith_1853_p010_l02: 1,
        byu_job_smith_1853_p007_l02: 2,
        byu_job_smith_1853_p007_l15: 3,
        byu_job_smith_1853_p007_l16: 4,
        byu_job_smith_1853_p007_l17: 5,
        byu_job_smith_1853_p007_l01: 6,
        byu_job_smith_1853_p005_l04: 7,
        byu_job_smith_1853_p010_l03: 8
      };
      const items = NEON_PACK.phase2
        .filter(x => x.collection === collection)
        .sort((a, b) => (orderBoost[a.id] ?? 99) - (orderBoost[b.id] ?? 99));

      if (collection === "talmage_1924_1932") {
        ctxBox.innerHTML = "<strong>Apostle James E. Talmage Pocket Diaries (1924, 1927, 1930, 1932)</strong> (BYU Special Collections, Centenary Pitman): 13 entries across all four public-domain volumes covering Quorum of the Twelve meetings, Tabernacle sermons with Elder David O. McKay and Elder B. H. Roberts, Handel's <em>Messiah</em>, London &amp; Belfast mission travel, and his 70th birthday. Click any ink crop to zoom.";
      } else if (collection === "bullock_halliday") {
        ctxBox.innerHTML = "<strong>Thomas Bullock (1858) &amp; George Halliday (1850)</strong> (BYU Special Collections, 1852 Pitman): Bullock's May 27, 1858 Utah War journal quoting a letter from President Brigham Young and Governor Alfred Cumming, plus Halliday's 1850 British Mission diary naming Apostles Franklin D. Richards and Lorenzo Snow. Click any ink crop to zoom.";
      } else {
        ctxBox.innerHTML = "<strong>Job Smith 1853 British Mission Journal</strong> (BYU MSS 881, 1852 9th Edition Pitman): Wellingborough conference minutes (<code>p007</code>), Sept. 26 diary entry (<code>p005</code>), and personal prayer (<code>p010</code>). Click any ink crop to zoom.";
      }

      const confMap = { high: "Clear", med: "Likely", medium: "Likely", low: "Uncertain", open: "Uncertain" };
      mount.innerHTML = items.map((item, idx) => {
        const openAttr = idx === 0 ? " open" : "";
        const loadAttr = idx === 0 ? "eager" : "lazy";
        const srcHtml = item.source_url
          ? ` &middot; <a href="${esc(item.source_url)}" target="_blank" rel="noopener">BYU scan &rarr;</a>`
          : "";
        const rows = (item.proofs || []).map(p => {
          const c = (p.conf || "med").toLowerCase();
          const cLabel = confMap[c] || "Likely";
          return `<tr>
            <td class="mono">${esc(p.num)}</td>
            <td class="glyph-cell">
              <button type="button" class="glyph-btn"
                data-num="${esc(p.num)}"
                data-word="${esc(p.chosen)}"
                data-ink="${esc(p.ink_glyph)}"
                data-edt="${esc(p.edt_glyph)}"
                data-strokes="${esc(p.stroke_names)}"
                data-obs="${esc(p.obs)}"
                data-cands="${esc(p.cands)}"
                data-src="${esc(item.date_header + " (" + item.id + ")")}"
                title="Inspect 4x original ink and thickness map for ${esc(p.chosen)}">
                <img src="${esc(p.ink_glyph)}" loading="lazy" alt="Original ink outline ${esc(p.num)}: ${esc(p.chosen)}" />
              </button>
            </td>
            <td class="stroke-col">${esc(p.stroke_names)}</td>
            <td class="chosen-col"><strong>${esc(p.chosen)}</strong></td>
            <td class="conf-col"><span class="conf-${esc(c)}">${esc(cLabel)}</span></td>
          </tr>`;
        }).join("");

        return `<article class="neon-entry">
          <div class="neon-entry-meta">
            <span>${esc(item.edition)}</span>
            <code>${esc(item.id)}</code>
          </div>
          <h4>${esc(item.date_header)}</h4>
          <p class="neon-ms">${esc(item.manuscript)}${srcHtml}</p>
          <div class="neon-strip-box">
            <img src="${esc(item.web_img)}" loading="${loadAttr}" alt="Original ink and stroke-thickness map for ${esc(item.id)}" />
            <div class="neon-strip-foot">
              <span>Top: original ink with green baseline &middot; Bottom: stroke-thickness color map</span>
              <a href="${esc(item.banded_img)}" target="_blank" rel="noopener">Open full-resolution strip &rarr;</a>
            </div>
          </div>
          <div class="neon-transcript">
            <div class="neon-transcript-k">Transcript</div>
            <div class="neon-transcript-text">${esc(item.decoded_text)}</div>
            <div class="neon-transcript-conf">${esc(item.confidence)}</div>
          </div>
          <details class="neon-proof-details"${openAttr}>
            <summary>Outline breakdown (${(item.proofs || []).length} outlines &middot; click any ink crop to zoom)</summary>
            <div class="tablewrap" style="margin-top:8px;">
              <table class="neon-proof-tbl">
                <thead>
                  <tr>
                    <th>#</th>
                    <th>Original Ink</th>
                    <th>Pitman Strokes</th>
                    <th>Decoded</th>
                    <th>Reading</th>
                  </tr>
                </thead>
                <tbody>${rows}</tbody>
              </table>
            </div>
          </details>
        </article>`;
      }).join("");
    }

    function renderPhase1() {
      const p1 = NEON_PACK.phase1;
      ctxBox.innerHTML = `<strong>Blind Book Verification (10 Unseen Lines):</strong> Tested blind across Psalms (1900), Acts (1867), and the <em>Phonographic Reader</em> (1877). Ink-level audit confirms <strong>147 of 148</strong> printed words exact, with one misread (<code>tried</code> vs. <code>contrived</code> on a faint <code>con-</code> dot).`;

      mount.innerHTML = p1.lines.map((line, idx) => {
        const f1 = (line.token_f1 * 100).toFixed(2);
        const cer = (line.cer * 100).toFixed(2);
        const wer = (line.wer * 100).toFixed(2);
        const loadAttr = idx === 0 ? "eager" : "lazy";
        return `<article class="neon-entry">
          <div class="neon-entry-meta">
            <span>${esc(line.book)}</span>
            <span>F1 <strong>${f1}%</strong> &middot; CER ${cer}% &middot; WER ${wer}%</span>
          </div>
          <h4>${esc(line.id)} (${line.n_outlines} outlines)</h4>
          <div class="neon-strip-box">
            <img src="${esc(line.web_img)}" loading="${loadAttr}" alt="Blind printed-book test strip ${esc(line.id)}" />
            <div class="neon-strip-foot">
              <span>Unseen printed-book test strip</span>
              <a href="${esc(line.banded_img)}" target="_blank" rel="noopener">Open full-resolution strip &rarr;</a>
            </div>
          </div>
          <div class="neon-ref-grid">
            <div class="neon-ref-box">
              <strong>Blind Output</strong>
              <span>${esc(line.hyp)}</span>
            </div>
            <div class="neon-ref-box neon-ref-key">
              <strong>Reference Key</strong>
              <span>${esc(line.ref)}</span>
            </div>
          </div>
        </article>`;
      }).join("");
    }

    tabs.forEach(btn => {
      btn.addEventListener("click", () => {
        const tab = btn.dataset.neonTab;
        tabs.forEach(b => {
          const on = b === btn;
          b.classList.toggle("is-active", on);
          b.setAttribute("aria-selected", on ? "true" : "false");
        });
        if (tab === "phase1_blind") renderPhase1();
        else renderPhase2(tab);
      });
    });

    renderPhase2("talmage_1924_1932");
  })();
})();

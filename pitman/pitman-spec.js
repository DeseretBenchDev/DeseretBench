/* AUTO-GENERATED from data/pitman/pitman_spec.json by deseretbench.pitman.spec.
 * Do not hand-edit; regenerate with `python -m deseretbench.build_site`.
 * Single canonical browser Pitman engine shared by pitman-page.js and pitman-trainer.js.
 */
(function (root) {
  "use strict";

  const SPEC = {"version":"pitman_1852_canonical_v1","strokes":{"P":{"kind":"straight","weight":"light","dx":0.5,"dy":0.8660254,"bulge":0.0,"direction":"down","pair_mate":"B","name":"Pee","sound":"p (pay)","dir_label":"Down 60 deg (\\)","group":"straight"},"B":{"kind":"straight","weight":"heavy","dx":0.5,"dy":0.8660254,"bulge":0.0,"direction":"down","pair_mate":"P","name":"Bee","sound":"b (bay)","dir_label":"Down 60 deg (\\)","group":"straight"},"T":{"kind":"straight","weight":"light","dx":0.0,"dy":1.0,"bulge":0.0,"direction":"down","pair_mate":"D","name":"Tee","sound":"t (tea)","dir_label":"Down 90 deg (|)","group":"straight"},"D":{"kind":"straight","weight":"heavy","dx":0.0,"dy":1.0,"bulge":0.0,"direction":"down","pair_mate":"T","name":"Dee","sound":"d (day)","dir_label":"Down 90 deg (|)","group":"straight"},"CH":{"kind":"straight","weight":"light","dx":-0.5,"dy":0.8660254,"bulge":0.0,"direction":"down","pair_mate":"J","name":"Chay","sound":"ch (chew)","dir_label":"Down 60 deg (/)","group":"straight"},"J":{"kind":"straight","weight":"heavy","dx":-0.5,"dy":0.8660254,"bulge":0.0,"direction":"down","pair_mate":"CH","name":"Jay","sound":"j (jaw)","dir_label":"Down 60 deg (/)","group":"straight"},"K":{"kind":"straight","weight":"light","dx":1.0,"dy":0.0,"bulge":0.0,"direction":"horiz","pair_mate":"G","name":"Kay","sound":"k (key)","dir_label":"Right 0 deg (--)","group":"straight"},"G":{"kind":"straight","weight":"heavy","dx":1.0,"dy":0.0,"bulge":0.0,"direction":"horiz","pair_mate":"K","name":"Gay","sound":"g (gay)","dir_label":"Right 0 deg (--)","group":"straight"},"F":{"kind":"arc","weight":"light","dx":0.70710678,"dy":0.70710678,"bulge":0.27,"direction":"down","pair_mate":"V","name":"Ef","sound":"f (fee)","dir_label":"Down-right curve","group":"curved"},"V":{"kind":"arc","weight":"heavy","dx":0.70710678,"dy":0.70710678,"bulge":0.27,"direction":"down","pair_mate":"F","name":"Vee","sound":"v (vie)","dir_label":"Down-right curve","group":"curved"},"TH":{"kind":"arc","weight":"light","dx":0.0,"dy":1.0,"bulge":0.27,"direction":"down","pair_mate":"DH","name":"Ith","sound":"th (thin)","dir_label":"Down left-curve (","group":"curved"},"DH":{"kind":"arc","weight":"heavy","dx":0.0,"dy":1.0,"bulge":0.27,"direction":"down","pair_mate":"TH","name":"Thee","sound":"dh (thy)","dir_label":"Down left-curve (","group":"curved"},"S":{"kind":"arc","weight":"light","dx":0.0,"dy":1.0,"bulge":-0.27,"direction":"down","pair_mate":"Z","name":"Ess","sound":"s (see)","dir_label":"Down right-curve )","group":"curved"},"Z":{"kind":"arc","weight":"heavy","dx":0.0,"dy":1.0,"bulge":-0.27,"direction":"down","pair_mate":"S","name":"Zee","sound":"z (zeal)","dir_label":"Down right-curve )","group":"curved"},"SH":{"kind":"arc","weight":"light","dx":-0.70710678,"dy":0.70710678,"bulge":0.27,"direction":"down","pair_mate":"ZH","name":"Ish","sound":"sh (she)","dir_label":"Down-left curve","group":"curved"},"ZH":{"kind":"arc","weight":"heavy","dx":-0.70710678,"dy":0.70710678,"bulge":0.27,"direction":"down","pair_mate":"SH","name":"Zhee","sound":"zh (vision)","dir_label":"Down-left curve","group":"curved"},"M":{"kind":"arc","weight":"light","dx":1.0,"dy":0.0,"bulge":-0.27,"direction":"horiz","pair_mate":null,"name":"Em","sound":"m (may)","dir_label":"Right upper arch","group":"sonorant"},"N":{"kind":"arc","weight":"light","dx":1.0,"dy":0.0,"bulge":0.27,"direction":"horiz","pair_mate":"NG","name":"En","sound":"n (no)","dir_label":"Right lower dish","group":"sonorant"},"NG":{"kind":"arc","weight":"heavy","dx":1.0,"dy":0.0,"bulge":0.27,"direction":"horiz","pair_mate":"N","name":"Ing","sound":"ng (sing)","dir_label":"Heavy lower dish","group":"sonorant"},"L":{"kind":"arc","weight":"light","dx":0.70710678,"dy":-0.70710678,"bulge":0.27,"direction":"up","pair_mate":null,"name":"El","sound":"l (lay)","dir_label":"Up-right curve","group":"sonorant"},"R_DOWN":{"kind":"arc","weight":"light","dx":0.70710678,"dy":0.70710678,"bulge":-0.27,"direction":"down","pair_mate":null,"name":"Ar","sound":"r (air)","dir_label":"Down-right curve","group":"sonorant"},"R_UP":{"kind":"straight","weight":"light","dx":0.8660254,"dy":-0.5,"bulge":0.0,"direction":"up","pair_mate":null,"name":"Ray","sound":"r (ray)","dir_label":"Up 30 deg straight","group":"sonorant"},"W":{"kind":"hook_straight","weight":"light","dx":0.8660254,"dy":-0.5,"bulge":-0.14,"direction":"up","pair_mate":null,"name":"Way","sound":"w (way)","dir_label":"Up 30 deg + hook","group":"sonorant"},"Y":{"kind":"hook_straight","weight":"light","dx":0.8660254,"dy":-0.5,"bulge":0.14,"direction":"up","pair_mate":null,"name":"Yay","sound":"y (yea)","dir_label":"Up 30 deg + hook","group":"sonorant"},"H":{"kind":"circle_straight","weight":"light","dx":0.8660254,"dy":-0.5,"bulge":0.0,"direction":"up","pair_mate":null,"name":"Hay","sound":"h (hay)","dir_label":"Up 30 deg + circle","group":"sonorant"},"S_CIRCLE":{"kind":"circle","weight":"light","dx":0.0,"dy":0.0,"bulge":0.0,"direction":"attach","pair_mate":null,"name":"Ess Circle","sound":"s/z (attached)","dir_label":"Small circle attachment","group":null}},"paired_consonants":[["P","B"],["T","D"],["CH","J"],["K","G"],["F","V"],["TH","DH"],["S","Z"],["SH","ZH"],["N","NG"]],"trainer_groups":[{"key":"straight","title":"Straight Explodents (8 strokes: 4 angles, light vs. heavy)","note":"Paired voiceless (light) and voiced (heavy) consonants share identical angle and stroke direction.","symbols":["P","B","T","D","CH","J","K","G"]},{"key":"curved","title":"Curved Continuants (8 strokes: quarter-circle arcs)","note":"Fricatives and sibilants form symmetric shallow quarter-circle arcs, light for voiceless and heavy for voiced.","symbols":["F","V","TH","DH","S","Z","SH","ZH"]},{"key":"sonorant","title":"Nasals, Liquids, Coalescents & Aspirate (9 strokes including dual R)","note":"R has two forms: downward curved Ar (down-right) and 30-degree upward straight Ray (shallower than downward 60-degree Chay).","symbols":["M","N","NG","L","R_DOWN","R_UP","W","Y","H"]}],"lexicon":{"the":[2,["DH"]],"of":[1,["V"]],"to":[3,["T"]],"in":[1,["N"]],"and":[1,["N","D"]],"a":[2,["K"]],"we":[1,["W"]],"they":[2,["DH"]],"them":[2,["DH","M"]],"this":[2,["DH","S_CIRCLE"]],"that":[1,["DH","T"]],"with":[1,["W","TH"]],"at":[1,["T"]],"on":[1,["N"]],"for":[2,["F","R_DOWN"]],"by":[1,["B"]],"from":[2,["F","R_DOWN","M"]],"is":[1,["S_CIRCLE","Z"]],"was":[2,["W","Z"]],"shall":[2,["SH"]],"will":[1,["L"]],"have":[2,["V"]],"had":[3,["D"]],"came":[2,["K","M"]],"come":[2,["K","M"]],"gave":[2,["G","V"]],"give":[1,["G","V"]],"spoke":[2,["S_CIRCLE","P","K"]],"speak":[1,["S_CIRCLE","P","K"]],"bring":[1,["B","R_UP","NG"]],"build":[3,["B","L","D"]],"walk":[1,["W","K"]],"stand":[1,["S_CIRCLE","T","N","D"]],"judge":[2,["J","J"]],"teach":[1,["T","CH"]],"vision":[1,["V","ZH","N"]],"measure":[2,["M","ZH","R_DOWN"]],"people":[1,["P","P","L"]],"valley":[1,["V","L"]],"faith":[2,["F","TH"]],"bread":[2,["B","R_UP","D"]],"water":[1,["W","T","R_DOWN"]],"camp":[1,["K","M","P"]],"god":[1,["G","D"]],"lord":[1,["L","R_DOWN","D"]],"peace":[1,["P","S_CIRCLE"]],"strength":[2,["S_CIRCLE","T","R_UP","NG","TH"]],"day":[2,["D"]],"house":[3,["H","S_CIRCLE"]],"mountains":[3,["M","N","T","N","S_CIRCLE"]],"brother":[2,["B","R_UP","DH","R_DOWN"]],"young":[2,["Y","NG"]],"saints":[2,["S_CIRCLE","N","T","S_CIRCLE"]],"noon":[3,["N","N"]],"church":[2,["CH","R_DOWN","CH"]],"truth":[3,["T","R_UP","TH"]],"zion":[1,["Z","N"]],"earth":[2,["R_DOWN","TH"]],"heaven":[2,["H","V","N"]],"spirit":[1,["S_CIRCLE","P","R_UP","T"]],"heart":[1,["H","R_DOWN","T"]],"hand":[1,["H","N","D"]],"land":[1,["L","N","D"]],"song":[1,["S_CIRCLE","NG"]],"path":[1,["P","TH"]],"voice":[1,["V","S_CIRCLE"]],"joy":[1,["J"]],"gold":[2,["G","L","D"]],"good":[3,["G","D"]],"bad":[1,["B","D"]],"book":[3,["B","K"]],"page":[2,["P","J"]],"chief":[1,["CH","F"]],"bishop":[1,["B","SH","P"]],"zeal":[1,["Z","L"]],"treasure":[2,["T","R_UP","ZH","R_DOWN"]],"morning":[1,["M","R_DOWN","N","NG"]],"evening":[1,["V","N","NG"]],"journey":[2,["J","R_DOWN","N"]],"desert":[2,["D","Z","R_DOWN","T"]],"wagon":[1,["W","G","N"]],"river":[1,["R_UP","V","R_DOWN"]],"field":[1,["F","L","D"]],"seed":[1,["S_CIRCLE","D"]],"harvest":[1,["H","R_DOWN","V","S_CIRCLE","T"]],"counsel":[3,["K","N","S_CIRCLE","L"]],"king":[1,["K","NG"]],"deep":[3,["D","P"]],"keep":[1,["K","P"]],"food":[3,["F","D"]],"wood":[3,["W","D"]],"youth":[3,["Y","TH"]],"see":[1,["S"]],"say":[2,["S"]],"saw":[1,["S"]]},"fallback_digraphs":{"ch":"CH","sh":"SH","th":"TH","ng":"NG","zh":"ZH","ph":"F"},"fallback_map":{"p":"P","b":"B","t":"T","d":"D","k":"K","c":"K","g":"G","f":"F","v":"V","s":"S_CIRCLE","z":"Z","j":"J","m":"M","n":"N","l":"L","r":"R_UP","w":"W","y":"Y","h":"H","q":"K","x":"K"},"stage2_lattice":{"PT":{"pos":1,"strokes":["P","T"],"altStrokes":["B","D"],"label":"Above line · P-T","altLabel":"Heavy pair · B-D","candidates":[{"word":"part","fromAlt":false,"priors":{"sermon":0.44,"trial":0.36,"diary":0.4}},{"word":"pit","fromAlt":false,"priors":{"sermon":0.14,"trial":0.08,"diary":0.16}},{"word":"pat","fromAlt":false,"priors":{"sermon":0.06,"trial":0.09,"diary":0.12}},{"word":"put","fromAlt":false,"priors":{"sermon":0.28,"trial":0.35,"diary":0.25}},{"word":"body","fromAlt":true,"priors":{"sermon":0.22,"trial":0.46,"diary":0.18}}]},"BR":{"pos":2,"strokes":["B","R_UP"],"altStrokes":["P","R_UP"],"label":"On line · B-R","altLabel":"Light pair · P-R","candidates":[{"word":"bear","fromAlt":false,"priors":{"sermon":0.46,"trial":0.28,"diary":0.34}},{"word":"brother","fromAlt":false,"priors":{"sermon":0.36,"trial":0.16,"diary":0.38}},{"word":"bar","fromAlt":false,"priors":{"sermon":0.05,"trial":0.42,"diary":0.07}},{"word":"bore","fromAlt":false,"priors":{"sermon":0.1,"trial":0.12,"diary":0.18}},{"word":"prayer","fromAlt":true,"priors":{"sermon":0.52,"trial":0.1,"diary":0.44}}]},"GD":{"pos":1,"strokes":["G","D"],"altStrokes":["K","T"],"label":"Above line · G-D","altLabel":"Below line · G-D","candidates":[{"word":"God","fromAlt":false,"priors":{"sermon":0.78,"trial":0.26,"diary":0.52}},{"word":"guide","fromAlt":false,"priors":{"sermon":0.11,"trial":0.12,"diary":0.24}},{"word":"guard","fromAlt":false,"priors":{"sermon":0.06,"trial":0.54,"diary":0.14}},{"word":"good","fromAlt":true,"priors":{"sermon":0.38,"trial":0.24,"diary":0.42}},{"word":"court","fromAlt":true,"priors":{"sermon":0.06,"trial":0.56,"diary":0.05}}]},"KM":{"pos":2,"strokes":["K","M"],"altStrokes":["G","M"],"label":"On line · K-M","altLabel":"Above line · K-M","candidates":[{"word":"came","fromAlt":false,"priors":{"sermon":0.38,"trial":0.54,"diary":0.56}},{"word":"come","fromAlt":false,"priors":{"sermon":0.52,"trial":0.28,"diary":0.26}},{"word":"comb","fromAlt":false,"priors":{"sermon":0.02,"trial":0.02,"diary":0.05}},{"word":"camp","fromAlt":true,"priors":{"sermon":0.14,"trial":0.16,"diary":0.58}},{"word":"game","fromAlt":true,"priors":{"sermon":0.04,"trial":0.08,"diary":0.14}}]},"PL":{"pos":1,"strokes":["P","L"],"altStrokes":["B","L"],"label":"Above line · P-L","altLabel":"Heavy pair · B-L","candidates":[{"word":"people","fromAlt":false,"priors":{"sermon":0.68,"trial":0.48,"diary":0.44}},{"word":"apply","fromAlt":false,"priors":{"sermon":0.14,"trial":0.22,"diary":0.12}},{"word":"pillar","fromAlt":false,"priors":{"sermon":0.12,"trial":0.05,"diary":0.1}},{"word":"pile","fromAlt":false,"priors":{"sermon":0.04,"trial":0.09,"diary":0.22}},{"word":"ball","fromAlt":true,"priors":{"sermon":0.06,"trial":0.62,"diary":0.18}}]},"FTH":{"pos":2,"strokes":["F","TH"],"altStrokes":["V","DH"],"label":"On line · F-TH","altLabel":"Heavy pair · V-DH","candidates":[{"word":"faith","fromAlt":false,"priors":{"sermon":0.74,"trial":0.22,"diary":0.54}},{"word":"fifth","fromAlt":false,"priors":{"sermon":0.06,"trial":0.34,"diary":0.18}},{"word":"father","fromAlt":false,"priors":{"sermon":0.16,"trial":0.38,"diary":0.24}},{"word":"forth","fromAlt":false,"priors":{"sermon":0.08,"trial":0.12,"diary":0.1}},{"word":"vow","fromAlt":true,"priors":{"sermon":0.24,"trial":0.14,"diary":0.12}}]}}};

  const STROKE_INVENTORY = {};
  for (const [sym, s] of Object.entries(SPEC.strokes)) {
    STROKE_INVENTORY[sym] = {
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
    };
  }

  const LEXICON = SPEC.lexicon;
  const LATTICE_DATA = SPEC.stage2_lattice;
  const FALLBACK_DIGRAPHS = SPEC.fallback_digraphs;
  const FALLBACK_MAP = SPEC.fallback_map;

  const CONSONANT_GROUPS = SPEC.trainer_groups.map((grp) => ({
    title: grp.title,
    note: grp.note,
    items: grp.symbols.map((sym) => {
      const st = STROKE_INVENTORY[sym];
      return {
        symbol: sym,
        name: st.name,
        sound: st.sound,
        weight: st.weight,
        dir: st.dirLabel
      };
    })
  }));

  function encodePhrase(phrase, posMode) {
    const words = (phrase || "").trim().split(/\s+/).slice(0, 10);
    const out = [];
    for (const raw of words) {
      const clean = raw.toLowerCase().replace(/[^a-z]/g, "");
      if (!clean) continue;
      let pos = 2;
      let strokes = [];
      if (Object.prototype.hasOwnProperty.call(LEXICON, clean)) {
        pos = LEXICON[clean][0];
        strokes = LEXICON[clean][1].slice();
      } else {
        for (const ch of clean) {
          if ("ai".includes(ch)) { pos = 1; break; }
          if ("eo".includes(ch)) { pos = 2; break; }
          if ("u".includes(ch)) { pos = 3; break; }
        }
        let i = 0;
        while (i < clean.length) {
          const dg = clean.slice(i, i + 2);
          if (Object.prototype.hasOwnProperty.call(FALLBACK_DIGRAPHS, dg)) {
            strokes.push(FALLBACK_DIGRAPHS[dg]);
            i += 2;
          } else {
            const tok = FALLBACK_MAP[clean[i]];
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

  function sampleStrokePts(specOrSym, sx, sy, scale, numPts) {
    const spec = typeof specOrSym === "string" ? STROKE_INVENTORY[specOrSym] : specOrSym;
    const n = numPts || 28;
    if (spec.kind === "circle") {
      const r = 0.145 * scale;
      const cx = sx + r * 0.75;
      const cy = sy - r * 0.75;
      const pts = [];
      for (let k = 0; k <= n; k++) {
        const th = (2 * Math.PI * k) / n;
        pts.push([cx + r * Math.cos(th), cy + r * Math.sin(th)]);
      }
      return { pts, end: [sx + 0.18 * scale, sy] };
    }
    const dx = spec.dx * scale;
    const dy = spec.dy * scale;
    const ex = sx + dx;
    const ey = sy + dy;
    const len = Math.hypot(dx, dy) + 1e-9;
    const nx = -dy / len;
    const ny = dx / len;
    const pts = [];
    if (spec.kind === "hook_straight") {
      const hr = 0.13 * scale;
      const sign = spec.bulge >= 0 ? 1 : -1;
      const hx = sx + sign * nx * hr;
      const hy = sy + sign * ny * hr;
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
      const r = 0.135 * scale;
      const cx = sx - nx * r;
      const cy = sy - ny * r;
      for (let k = 0; k < 15; k++) {
        const th = (2 * Math.PI * k) / 14;
        pts.push([cx + r * Math.cos(th), cy + r * Math.sin(th)]);
      }
      for (let k = 1; k <= n; k++) pts.push([sx + dx * (k / n), sy + dy * (k / n)]);
      return { pts, end: [ex, ey] };
    }
    const mx = 0.5 * (sx + ex) + spec.bulge * scale * nx * 2.0;
    const my = 0.5 * (sy + ey) + spec.bulge * scale * ny * 2.0;
    for (let k = 0; k <= n; k++) {
      const t = k / n;
      const omt = 1 - t;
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
      if (pos === 1) return baseY - dy - 0.34 * scale;
      if (pos === 2) return baseY - dy;
      return baseY - 0.48 * dy;
    }
    if (pos === 1) return baseY - 0.34 * scale;
    if (pos === 2) return baseY;
    return baseY + 0.42 * scale;
  }

  function arrowHeadSVG(x, y, angRad, color) {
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
  }

  function renderConsonantSVG(specOrItem, edtMode) {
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
    for (const [px, py] of pts) {
      if (px < minX) minX = px;
      if (px > maxX) maxX = px;
      if (py < minY) minY = py;
      if (py > maxY) maxY = py;
    }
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
  }

  root.PITMAN_ENGINE = {
    SPEC,
    STROKE_INVENTORY,
    LEXICON,
    LATTICE_DATA,
    CONSONANT_GROUPS,
    encodePhrase,
    sampleStrokePts,
    initialAnchorY,
    renderConsonantSVG
  };
})(typeof window !== "undefined" ? window : globalThis);

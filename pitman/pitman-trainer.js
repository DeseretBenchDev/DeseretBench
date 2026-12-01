/* Zero-CDN Interactive 1852 Pitman Alphabet & Pioneer Grammalogue Trainer + Glyph Lightbox.
 * Strict CSP safe: zero inline scripts, zero eval, zero external CDNs.
 */
(function () {
  "use strict";

  function esc(s) {
    return String(s == null ? "" : s)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  /* =========================================================================
     1. VECTOR SVG PITMAN STROKE ENGINE
     ========================================================================= */
  function strokeColor(weight, edtMode, gold) {
    if (gold) return edtMode ? "#d98800" : "#1f1b16";
    if (!edtMode) return "#1f1b16";
    return weight === "heavy" ? "#d61f1f" : "#145cff";
  }

  function strokeWidth(weight) {
    return weight === "heavy" ? 5.0 : 1.9;
  }

  function arrowHead(x, y, angDeg, color) {
    var rad = (angDeg * Math.PI) / 180;
    var len = 5.5;
    var a1 = rad + Math.PI * 0.82;
    var a2 = rad - Math.PI * 0.82;
    var x1 = (x + len * Math.cos(a1)).toFixed(1);
    var y1 = (y + len * Math.sin(a1)).toFixed(1);
    var x2 = (x + len * Math.cos(a2)).toFixed(1);
    var y2 = (y + len * Math.sin(a2)).toFixed(1);
    return '<path d="M' + x1 + "," + y1 + " L" + x.toFixed(1) + "," + y.toFixed(1) + " L" + x2 + "," + y2 + '" fill="none" stroke="' + color + '" stroke-width="1.35" stroke-linecap="round" stroke-linejoin="round" opacity="0.72"/>';
  }

  function renderBaseline(y, w) {
    return (
      '<line x1="6" y1="' + (y - 16) + '" x2="' + (w - 6) + '" y2="' + (y - 16) + '" stroke="#c7d8cc" stroke-width="0.8" stroke-dasharray="3 3"/>' +
      '<line x1="6" y1="' + (y + 16) + '" x2="' + (w - 6) + '" y2="' + (y + 16) + '" stroke="#c7d8cc" stroke-width="0.8" stroke-dasharray="3 3"/>' +
      '<line x1="4" y1="' + y + '" x2="' + (w - 4) + '" y2="' + y + '" stroke="#0f9f4f" stroke-width="1.2" opacity="0.85"/>'
    );
  }

  // Render any of the 24 core consonants in a 76x64 SVG box
  function consonantSVG(spec, edtMode) {
    var c = strokeColor(spec.weight, edtMode, false);
    var sw = strokeWidth(spec.weight);
    var body = "";
    var arr = "";
    switch (spec.geom) {
      case "down60r": // Pee / Bee (\)
        body = '<line x1="27" y1="12" x2="49" y2="50" stroke="' + c + '" stroke-width="' + sw + '" stroke-linecap="round"/>';
        arr = arrowHead(54, 48, 60, "#6c6257");
        break;
      case "down90": // Tee / Dee (|)
        body = '<line x1="38" y1="11" x2="38" y2="52" stroke="' + c + '" stroke-width="' + sw + '" stroke-linecap="round"/>';
        arr = arrowHead(48, 49, 90, "#6c6257");
        break;
      case "down60l": // Chay / Jay (/)
        body = '<line x1="49" y1="12" x2="27" y2="50" stroke="' + c + '" stroke-width="' + sw + '" stroke-linecap="round"/>';
        arr = arrowHead(21, 48, 120, "#6c6257");
        break;
      case "horiz": // Kay / Gay (--)
        body = '<line x1="16" y1="34" x2="60" y2="34" stroke="' + c + '" stroke-width="' + sw + '" stroke-linecap="round"/>';
        arr = arrowHead(58, 25, 0, "#6c6257");
        break;
      case "arc_f": // Ef / Vee (\ curve)
        body = '<path d="M22,15 Q26,42 54,48" fill="none" stroke="' + c + '" stroke-width="' + sw + '" stroke-linecap="round"/>';
        arr = arrowHead(55, 40, 22, "#6c6257");
        break;
      case "arc_th": // Ith / Thee ( ( )
        body = '<path d="M44,12 Q24,32 44,52" fill="none" stroke="' + c + '" stroke-width="' + sw + '" stroke-linecap="round"/>';
        arr = arrowHead(48, 48, 70, "#6c6257");
        break;
      case "arc_s": // Ess / Zee ( ) )
        body = '<path d="M32,12 Q52,32 32,52" fill="none" stroke="' + c + '" stroke-width="' + sw + '" stroke-linecap="round"/>';
        arr = arrowHead(27, 48, 110, "#6c6257");
        break;
      case "arc_sh": // Ish / Zhee (/ curve)
        body = '<path d="M54,15 Q50,42 22,48" fill="none" stroke="' + c + '" stroke-width="' + sw + '" stroke-linecap="round"/>';
        arr = arrowHead(21, 41, 158, "#6c6257");
        break;
      case "arch_m": // Em (top arch)
        body = '<path d="M16,42 Q38,20 60,42" fill="none" stroke="' + c + '" stroke-width="' + sw + '" stroke-linecap="round"/>';
        arr = arrowHead(60, 32, 22, "#6c6257");
        break;
      case "dish_n": // En / Ing (bottom dish)
        body = '<path d="M16,24 Q38,46 60,24" fill="none" stroke="' + c + '" stroke-width="' + sw + '" stroke-linecap="round"/>';
        arr = arrowHead(60, 34, -22, "#6c6257");
        break;
      case "arc_l": // El (upward curve)
        body = '<path d="M22,48 Q26,22 54,16" fill="none" stroke="' + c + '" stroke-width="' + sw + '" stroke-linecap="round"/>';
        arr = arrowHead(56, 22, -25, "#6c6257");
        break;
      case "arc_ar": // Ar (downward R curve)
        body = '<path d="M54,16 Q26,22 22,48" fill="none" stroke="' + c + '" stroke-width="' + sw + '" stroke-linecap="round"/>';
        arr = arrowHead(28, 50, 115, "#6c6257");
        break;
      case "up30": // Ray (30 deg upward straight)
        body = '<line x1="16" y1="46" x2="60" y2="21" stroke="' + c + '" stroke-width="' + sw + '" stroke-linecap="round"/>';
        arr = arrowHead(58, 14, -30, "#6c6257");
        break;
      case "hook_way": // Way (initial right hook + up30)
        body = '<path d="M25,47 A5,5 0 1,1 18,43 L59,20" fill="none" stroke="' + c + '" stroke-width="' + sw + '" stroke-linecap="round" stroke-linejoin="round"/>';
        arr = arrowHead(58, 13, -30, "#6c6257");
        break;
      case "hook_yay": // Yay (initial left hook + up30)
        body = '<path d="M17,37 A5,5 0 1,0 24,44 L59,21" fill="none" stroke="' + c + '" stroke-width="' + sw + '" stroke-linecap="round" stroke-linejoin="round"/>';
        arr = arrowHead(58, 14, -30, "#6c6257");
        break;
      case "circ_hay": // Hay (initial circle + up30)
        body = '<circle cx="21" cy="45" r="5.2" fill="none" stroke="' + c + '" stroke-width="' + sw + '"/>' +
               '<line x1="25" y1="42" x2="59" y2="20" stroke="' + c + '" stroke-width="' + sw + '" stroke-linecap="round"/>';
        arr = arrowHead(58, 13, -30, "#6c6257");
        break;
      default:
        body = '<line x1="18" y1="32" x2="58" y2="32" stroke="' + c + '" stroke-width="' + sw + '"/>';
    }
    return (
      '<svg class="pt-svg" viewBox="0 0 76 64" width="76" height="64" aria-hidden="true">' +
      '<line x1="8" y1="52" x2="68" y2="52" stroke="#0f9f4f" stroke-width="1" opacity="0.55"/>' +
      body +
      arr +
      "</svg>"
    );
  }

  var CONSONANT_GROUPS = [
    {
      title: "Straight Explodents (8 strokes: 4 angles, light vs. heavy)",
      note: "Paired voiceless (light) and voiced (heavy) consonants share identical angle and stroke direction.",
      items: [
        { name: "Pee", sound: "p (pay)", weight: "light", geom: "down60r", dir: "Down 60 deg (\\)" },
        { name: "Bee", sound: "b (bay)", weight: "heavy", geom: "down60r", dir: "Down 60 deg (\\)" },
        { name: "Tee", sound: "t (tea)", weight: "light", geom: "down90", dir: "Down 90 deg (|)" },
        { name: "Dee", sound: "d (day)", weight: "heavy", geom: "down90", dir: "Down 90 deg (|)" },
        { name: "Chay", sound: "ch (chew)", weight: "light", geom: "down60l", dir: "Down 60 deg (/)" },
        { name: "Jay", sound: "j (jaw)", weight: "heavy", geom: "down60l", dir: "Down 60 deg (/)" },
        { name: "Kay", sound: "k (key)", weight: "light", geom: "horiz", dir: "Right 0 deg (--)" },
        { name: "Gay", sound: "g (gay)", weight: "heavy", geom: "horiz", dir: "Right 0 deg (--)" }
      ]
    },
    {
      title: "Curved Continuants (8 strokes: quarter-circle arcs)",
      note: "Fricatives and sibilants form symmetric shallow quarter-circle arcs, light for voiceless and heavy for voiced.",
      items: [
        { name: "Ef", sound: "f (fee)", weight: "light", geom: "arc_f", dir: "Down-right curve" },
        { name: "Vee", sound: "v (vie)", weight: "heavy", geom: "arc_f", dir: "Down-right curve" },
        { name: "Ith", sound: "th (thin)", weight: "light", geom: "arc_th", dir: "Down left-curve (" },
        { name: "Thee", sound: "dh (thy)", weight: "heavy", geom: "arc_th", dir: "Down left-curve (" },
        { name: "Ess", sound: "s (see)", weight: "light", geom: "arc_s", dir: "Down right-curve )" },
        { name: "Zee", sound: "z (zeal)", weight: "heavy", geom: "arc_s", dir: "Down right-curve )" },
        { name: "Ish", sound: "sh (she)", weight: "light", geom: "arc_sh", dir: "Down-left curve" },
        { name: "Zhee", sound: "zh (vision)", weight: "heavy", geom: "arc_sh", dir: "Down-left curve" }
      ]
    },
    {
      title: "Nasals, Liquids, Coalescents & Aspirate (9 strokes including dual R)",
      note: "R has two forms: downward curved Ar and 30-degree upward straight Ray (shallower than downward 60-degree Chay).",
      items: [
        { name: "Em", sound: "m (may)", weight: "light", geom: "arch_m", dir: "Right upper arch" },
        { name: "En", sound: "n (no)", weight: "light", geom: "dish_n", dir: "Right lower dish" },
        { name: "Ing", sound: "ng (sing)", weight: "heavy", geom: "dish_n", dir: "Heavy lower dish" },
        { name: "El", sound: "l (lay)", weight: "light", geom: "arc_l", dir: "Up-right curve" },
        { name: "Ar", sound: "r (air)", weight: "light", geom: "arc_ar", dir: "Down-left curve" },
        { name: "Ray", sound: "r (ray)", weight: "light", geom: "up30", dir: "Up 30 deg straight" },
        { name: "Way", sound: "w (way)", weight: "light", geom: "hook_way", dir: "Up 30 deg + hook" },
        { name: "Yay", sound: "y (yea)", weight: "light", geom: "hook_yay", dir: "Up 30 deg + hook" },
        { name: "Hay", sound: "h (hay)", weight: "light", geom: "circ_hay", dir: "Up 30 deg + circle" }
      ]
    }
  ];

  /* =========================================================================
     2. MODIFIERS & 1852 VOWELS DATA
     ========================================================================= */
  var MODIFIERS = [
    {
      name: "circle-s",
      meaning: "Initial, medial, or final s / z",
      example: "Smith (circle-s + Em + Ith)",
      svg: '<svg class="pt-svg" viewBox="0 0 92 60" width="92" height="60" aria-hidden="true">' +
        renderBaseline(44, 92) +
        '<circle cx="29" cy="18" r="5" fill="#fff2cc" stroke="#c98600" stroke-width="2"/>' +
        '<line x1="33" y1="21" x2="51" y2="50" stroke="#145cff" stroke-width="2.1" stroke-linecap="round"/>' +
        "</svg>"
    },
    {
      name: "sw-circle",
      meaning: "Large initial circle for sw- (or medial ses/sez)",
      example: "sweet, exercises (large circle-ses)",
      svg: '<svg class="pt-svg" viewBox="0 0 92 60" width="92" height="60" aria-hidden="true">' +
        renderBaseline(44, 92) +
        '<circle cx="30" cy="20" r="8.5" fill="#fff2cc" stroke="#c98600" stroke-width="2"/>' +
        '<line x1="37" y1="25" x2="55" y2="50" stroke="#145cff" stroke-width="2.1" stroke-linecap="round"/>' +
        "</svg>"
    },
    {
      name: "st-loop",
      meaning: "Small half-stroke loop for st / sd (voiced zd)",
      example: "past (Pee + st-loop), proposed",
      svg: '<svg class="pt-svg" viewBox="0 0 92 60" width="92" height="60" aria-hidden="true">' +
        renderBaseline(44, 92) +
        '<line x1="28" y1="12" x2="50" y2="48" stroke="#145cff" stroke-width="2.1" stroke-linecap="round"/>' +
        '<path d="M50,48 C62,42 48,26 40,32" fill="#fff2cc" fill-opacity="0.7" stroke="#c98600" stroke-width="2" stroke-linecap="round"/>' +
        "</svg>"
    },
    {
      name: "str-loop",
      meaning: "Large two-thirds loop for final -ster / -str",
      example: "master (Em + str-loop)",
      svg: '<svg class="pt-svg" viewBox="0 0 92 60" width="92" height="60" aria-hidden="true">' +
        renderBaseline(44, 92) +
        '<line x1="26" y1="11" x2="52" y2="50" stroke="#145cff" stroke-width="2.1" stroke-linecap="round"/>' +
        '<path d="M52,50 C70,40 46,16 34,24" fill="#fff2cc" fill-opacity="0.7" stroke="#c98600" stroke-width="2" stroke-linecap="round"/>' +
        "</svg>"
    },
    {
      name: "r-hook",
      meaning: "Small initial hook (left/inside) adds R: pr, br, tr, fr",
      example: "prayer, President, from, Branch",
      svg: '<svg class="pt-svg" viewBox="0 0 92 60" width="92" height="60" aria-hidden="true">' +
        renderBaseline(44, 92) +
        '<path d="M27,20 A6,6 0 1,1 35,14 L56,48" fill="none" stroke="#145cff" stroke-width="2.2" stroke-linecap="round"/>' +
        "</svg>"
    },
    {
      name: "l-hook",
      meaning: "Small initial hook (right/opposite) adds L: pl, bl, kl",
      example: "please (Pee l-hook + circle-s)",
      svg: '<svg class="pt-svg" viewBox="0 0 92 60" width="92" height="60" aria-hidden="true">' +
        renderBaseline(44, 92) +
        '<path d="M41,11 A6,6 0 1,0 33,17 L54,50" fill="none" stroke="#145cff" stroke-width="2.2" stroke-linecap="round"/>' +
        "</svg>"
    },
    {
      name: "n-hook",
      meaning: "Small final hook adds N on straight or curved strokes",
      example: "opened, sustain, sermon, Monday",
      svg: '<svg class="pt-svg" viewBox="0 0 92 60" width="92" height="60" aria-hidden="true">' +
        renderBaseline(44, 92) +
        '<path d="M30,13 L52,47 A6,6 0 1,1 43,49" fill="none" stroke="#145cff" stroke-width="2.2" stroke-linecap="round"/>' +
        "</svg>"
    },
    {
      name: "f/v-hook",
      meaning: "Small final hook (right side of straights) adds F / V",
      example: "chief (Chay + f-hook), prove",
      svg: '<svg class="pt-svg" viewBox="0 0 92 60" width="92" height="60" aria-hidden="true">' +
        renderBaseline(44, 92) +
        '<path d="M30,13 L50,47 A6,6 0 1,0 58,41" fill="none" stroke="#145cff" stroke-width="2.2" stroke-linecap="round"/>' +
        "</svg>"
    },
    {
      name: "shun-hook",
      meaning: "Large final hook adds -tion / -sion / -cian",
      example: "nation, salvation, motion",
      svg: '<svg class="pt-svg" viewBox="0 0 92 60" width="92" height="60" aria-hidden="true">' +
        renderBaseline(44, 92) +
        '<path d="M26,13 L48,47 A11,11 0 1,0 64,37" fill="none" stroke="#145cff" stroke-width="2.2" stroke-linecap="round"/>' +
        "</svg>"
    },
    {
      name: "halving",
      meaning: "Half-length stroke adds T (light) or D (heavy)",
      example: "God (halved Gay), that (halved Thee), Meeting",
      svg: '<svg class="pt-svg" viewBox="0 0 92 60" width="92" height="60" aria-hidden="true">' +
        renderBaseline(44, 92) +
        '<line x1="20" y1="30" x2="48" y2="30" stroke="#9b9287" stroke-width="1.4" stroke-dasharray="3 2"/>' +
        '<line x1="56" y1="22" x2="72" y2="22" stroke="#d61f1f" stroke-width="4.8" stroke-linecap="round"/>' +
        '<text x="20" y="42" font-size="8.5" fill="#6b6257" font-family="monospace">full</text>' +
        '<text x="55" y="42" font-size="8.5" fill="#8b2c1a" font-family="monospace">half+d</text>' +
        "</svg>"
    },
    {
      name: "doubling",
      meaning: "Double-length curve adds -tr / -dr / -thr",
      example: "mother (doubled Em), letter (doubled El)",
      svg: '<svg class="pt-svg" viewBox="0 0 92 60" width="92" height="60" aria-hidden="true">' +
        renderBaseline(44, 92) +
        '<path d="M12,38 Q46,12 80,38" fill="none" stroke="#145cff" stroke-width="2.1" stroke-linecap="round"/>' +
        '<text x="24" y="54" font-size="8.5" fill="#6b6257" font-family="monospace">2x length = +tr/dr</text>' +
        "</svg>"
    }
  ];

  var VOWELS_1852 = [
    { pos: "1st (above)", hDot: "ee (see, thee, me)", lDot: "ih (if, Smith, it)", hDash: "aw (all, Lord)", lDash: "o (God, not, of)" },
    { pos: "2nd (on line)", hDot: "ay (may, prayer)", lDot: "eh (Elder, tennis)", hDash: "oh (Job, opened)", lDash: "uh (up, sustain)" },
    { pos: "3rd (through)", hDot: "ah (father, calm)", lDot: "ae (past, Samuel)", hDash: "oo (food, true)", lDash: "oo (good, book)" }
  ];

  /* =========================================================================
     3. TOP 20 LDS PIONEER GRAMMALOGUES (1852 9th Edition)
     ========================================================================= */
  function grammSVG(drawFn, edtMode) {
    return (
      '<svg class="pt-svg pt-svg-gramm" viewBox="0 0 88 64" width="88" height="64" aria-hidden="true">' +
      renderBaseline(40, 88) +
      drawFn(edtMode) +
      "</svg>"
    );
  }

  var PIONEER_GRAMMALOGUES = [
    {
      word: "the", pos: "1st (above)", strokes: "1st-pos heavy dot [1852 grammalogue]",
      note: "1852 9th Ed. puts 'the' above the line (1858 moved it onto the line).",
      draw: function (e) { return '<circle cx="44" cy="22" r="3.6" fill="' + strokeColor("heavy", e, true) + '"/>'; }
    },
    {
      word: "of", pos: "1st (above)", strokes: "1st-pos light oblique dash [grammalogue]",
      note: "Tiny light backslash above baseline; ubiquitous in conference minutes.",
      draw: function (e) { return '<line x1="39" y1="18" x2="47" y2="27" stroke="' + strokeColor("light", e, true) + '" stroke-width="2.1" stroke-linecap="round"/>'; }
    },
    {
      word: "to", pos: "2nd (on line)", strokes: "2nd-pos light oblique dash [grammalogue]",
      note: "Same light oblique dash as 'of', lowered onto the green baseline.",
      draw: function (e) { return '<line x1="39" y1="31" x2="47" y2="40" stroke="' + strokeColor("light", e, true) + '" stroke-width="2.1" stroke-linecap="round"/>'; }
    },
    {
      word: "and", pos: "2nd (on line)", strokes: "2nd-pos light dot [1852 grammalogue]",
      note: "Light dot on line in 1852 manuals (also written as an upward tick in rapid notes).",
      draw: function (e) { return '<circle cx="44" cy="36" r="2.3" fill="' + strokeColor("light", e, true) + '"/>'; }
    },
    {
      word: "in", pos: "1st (above)", strokes: "En (1st-pos) [grammalogue]",
      note: "Light lower-dish En floating above the baseline.",
      draw: function (e) { return '<path d="M26,20 Q44,32 62,20" fill="none" stroke="' + strokeColor("light", e, false) + '" stroke-width="2" stroke-linecap="round"/>'; }
    },
    {
      word: "Lord", pos: "1st (above)", strokes: "El (halved, 1st-pos) [grammalogue]",
      note: "Shortened upward El above the line (adds final -d by halving).",
      draw: function (e) { return '<path d="M35,31 Q37,19 52,15" fill="none" stroke="' + strokeColor("light", e, false) + '" stroke-width="2.1" stroke-linecap="round"/>'; }
    },
    {
      word: "God", pos: "1st (above)", strokes: "Gay (halved, 1st-pos) [grammalogue]",
      note: "Short heavy horizontal Gay above line; appears verbatim in Job Smith Prayer p010.",
      draw: function (e) { return '<line x1="33" y1="22" x2="55" y2="22" stroke="' + strokeColor("heavy", e, false) + '" stroke-width="5" stroke-linecap="round"/>'; }
    },
    {
      word: "spirit", pos: "1st (above)", strokes: "circle-s + Pee (r-hook, halved, 1st-pos) [grammalogue]",
      note: "Initial s-circle merged into r-hook on halved Pee above the line.",
      draw: function (e) { return '<circle cx="38" cy="14" r="3.4" fill="none" stroke="' + strokeColor("light", e, true) + '" stroke-width="1.9"/><line x1="39" y1="17" x2="50" y2="33" stroke="' + strokeColor("light", e, false) + '" stroke-width="2" stroke-linecap="round"/>'; }
    },
    {
      word: "kingdom", pos: "1st (above)", strokes: "Kay (1st-pos) [grammalogue]",
      note: "Full-length light horizontal Kay above line (in 1852 also 'can'/'common').",
      draw: function (e) { return '<line x1="25" y1="22" x2="63" y2="22" stroke="' + strokeColor("light", e, false) + '" stroke-width="2" stroke-linecap="round"/>'; }
    },
    {
      word: "brethren", pos: "2nd (on line)", strokes: "Bee (r-hook) + En [pioneer contraction]",
      note: "Heavy Bee with r-hook joined to En; constant in pioneer sermons & minutes.",
      draw: function (e) { return '<path d="M27,20 A4.5,4.5 0 1,1 33,16 L45,39" fill="none" stroke="' + strokeColor("heavy", e, false) + '" stroke-width="4.4" stroke-linecap="round"/><path d="M45,39 Q56,47 67,37" fill="none" stroke="' + strokeColor("light", e, false) + '" stroke-width="2" stroke-linecap="round"/>'; }
    },
    {
      word: "gospel", pos: "1st (above)", strokes: "Gay + circle-s + Pee (l-hook) [pioneer contraction]",
      note: "Heavy Gay + s-circle + Pee with l-hook; high-frequency sermon outline.",
      draw: function (e) { return '<line x1="20" y1="22" x2="44" y2="22" stroke="' + strokeColor("heavy", e, false) + '" stroke-width="4.6" stroke-linecap="round"/><circle cx="48" cy="22" r="3.5" fill="none" stroke="' + strokeColor("light", e, true) + '" stroke-width="1.8"/><path d="M51,24 L62,42" fill="none" stroke="' + strokeColor("light", e, false) + '" stroke-width="2" stroke-linecap="round"/>'; }
    },
    {
      word: "church", pos: "2nd (on line)", strokes: "Chay + Ar + Chay [pioneer shortform]",
      note: "Steep Chay joined to downward Ar and Chay (often contracted to Chay-Ar).",
      draw: function (e) { return '<line x1="56" y1="11" x2="43" y2="33" stroke="' + strokeColor("light", e, false) + '" stroke-width="2" stroke-linecap="round"/><path d="M43,33 Q33,38 30,52" fill="none" stroke="' + strokeColor("light", e, false) + '" stroke-width="2" stroke-linecap="round"/>'; }
    },
    {
      word: "shall", pos: "2nd (on line)", strokes: "Ish (2nd-pos) [grammalogue]",
      note: "Light curved Ish resting cleanly on the baseline.",
      draw: function (e) { return '<path d="M55,13 Q52,34 31,40" fill="none" stroke="' + strokeColor("light", e, false) + '" stroke-width="2.1" stroke-linecap="round"/>'; }
    },
    {
      word: "which", pos: "2nd (on line)", strokes: "Chay (2nd-pos) [grammalogue]",
      note: "Steep 60-degree light straight Chay resting on the baseline.",
      draw: function (e) { return '<line x1="53" y1="12" x2="36" y2="40" stroke="' + strokeColor("light", e, false) + '" stroke-width="2.1" stroke-linecap="round"/>'; }
    },
    {
      word: "have", pos: "2nd (on line)", strokes: "Vee (2nd-pos) [grammalogue]",
      note: "Heavy curved Vee resting on the baseline (light mate Ef = 'for').",
      draw: function (e) { return '<path d="M31,14 Q34,35 56,40" fill="none" stroke="' + strokeColor("heavy", e, false) + '" stroke-width="4.8" stroke-linecap="round"/>'; }
    },
    {
      word: "from", pos: "2nd (on line)", strokes: "Ef (r-hook, 2nd-pos) [grammalogue]",
      note: "Initial r-hook on curved light Ef; appears repeatedly in Job Smith p005 & p010.",
      draw: function (e) { return '<path d="M37,13 A4.5,4.5 0 1,0 31,18 Q34,35 56,40" fill="none" stroke="' + strokeColor("light", e, false) + '" stroke-width="2.1" stroke-linecap="round"/>'; }
    },
    {
      word: "with", pos: "1st (above)", strokes: "1st-pos Way semicircle [grammalogue]",
      note: "Small semicircle opening right above the line (also 'we' in 1852 notes).",
      draw: function (e) { return '<path d="M48,16 A8,8 0 0,0 48,29" fill="none" stroke="' + strokeColor("light", e, true) + '" stroke-width="2.2" stroke-linecap="round"/>'; }
    },
    {
      word: "for", pos: "2nd (on line)", strokes: "Ef (2nd-pos) [grammalogue]",
      note: "Light curved Ef resting on the baseline (heavy mate Vee = 'have').",
      draw: function (e) { return '<path d="M31,14 Q34,35 56,40" fill="none" stroke="' + strokeColor("light", e, false) + '" stroke-width="2" stroke-linecap="round"/>'; }
    },
    {
      word: "that", pos: "1st (above)", strokes: "Thee (halved, 1st-pos) [grammalogue]",
      note: "Shortened heavy left-curve Thee above baseline (halving adds final -t).",
      draw: function (e) { return '<path d="M47,12 Q35,22 47,32" fill="none" stroke="' + strokeColor("heavy", e, false) + '" stroke-width="4.8" stroke-linecap="round"/>'; }
    },
    {
      word: "will", pos: "2nd (on line)", strokes: "El (2nd-pos) [grammalogue]",
      note: "Upward light curve El starting on the baseline.",
      draw: function (e) { return '<path d="M31,40 Q35,20 56,14" fill="none" stroke="' + strokeColor("light", e, false) + '" stroke-width="2.1" stroke-linecap="round"/>'; }
    }
  ];

  // Real verified manuscript crops used in the Flash Drill
  var REAL_INK_DRILL = [
    {
      word: "past",
      strokes: "Pee + st-loop + 3rd-pos light dot",
      source: "Job Smith 1853, p007_l14 #3",
      ink: "byu_job_smith_1853_p007_l14_3_ink.webp",
      edt: "byu_job_smith_1853_p007_l14_3_edt.webp",
      explain: "Light downward Pee + final st-loop + 3rd-position light dot (short 'a' in 1852 scale)."
    },
    {
      word: "Meeting",
      strokes: "Em (halved: t) + 1st-pos heavy dot + final -ing dot",
      source: "Job Smith 1853, p007_l14 #6",
      ink: "byu_job_smith_1853_p007_l14_6_ink.webp",
      edt: "byu_job_smith_1853_p007_l14_6_edt.webp",
      explain: "Halved Em arch adds 't' (M-T), 1st-pos heavy dot gives 'ee', trailing dot adds '-ing'."
    },
    {
      word: "prayer",
      strokes: "Pee (r-hook) + 2nd-pos heavy dot + Ar",
      source: "Job Smith 1853, p007_l14 #10",
      ink: "byu_job_smith_1853_p007_l14_10_ink.webp",
      edt: "byu_job_smith_1853_p007_l14_10_edt.webp",
      explain: "Initial r-hook on light Pee (pr-) + 2nd-pos heavy dot ('ay') + downward curved Ar."
    },
    {
      word: "President",
      strokes: "Pee (r-hook) + circle-s + Dee + n-hook (halved: t)",
      source: "Job Smith 1853, p007_l14 #12",
      ink: "byu_job_smith_1853_p007_l14_12_ink.webp",
      edt: "byu_job_smith_1853_p007_l14_12_edt.webp",
      explain: "Classic pioneer outline: PR hook + medial circle-s + heavy Dee with halved n-hook (-dent)."
    },
    {
      word: "Smith.",
      strokes: "circle-s + Em + 1st-pos light dot + Ith + Pitman x-stop",
      source: "Job Smith 1853, p007_l14 #13-#14",
      ink: "byu_job_smith_1853_p007_l14_13_14_ink.webp",
      edt: "byu_job_smith_1853_p007_l14_13_14_edt.webp",
      explain: "Initial circle-s + Em arch + 1st-pos light dot ('ih') + light curved Ith + x full stop."
    },
    {
      word: "God",
      strokes: "Gay (halved: d, 1st-pos) [grammalogue]",
      source: "Job Smith 1853 Prayer, p010_l02 #8",
      ink: "byu_job_smith_1853_p010_l02_8_ink.webp",
      edt: "byu_job_smith_1853_p010_l02_8_edt.webp",
      explain: "Heavy horizontal Gay written at half length above the green baseline."
    },
    {
      word: "thee",
      strokes: "Thee + 1st-pos heavy dot (1852 scale: ee)",
      source: "Job Smith 1853 Prayer, p010_l02 #6",
      ink: "byu_job_smith_1853_p010_l02_6_ink.webp",
      edt: "byu_job_smith_1853_p010_l02_6_edt.webp",
      explain: "Heavy left-bulging vertical curve Thee with a 1st-position heavy 'ee' dot."
    },
    {
      word: "please",
      strokes: "Pee (l-hook) + 1st-pos heavy dot + circle-s",
      source: "Job Smith 1853 Prayer, p010_l02 #11",
      ink: "byu_job_smith_1853_p010_l02_11_ink.webp",
      edt: "byu_job_smith_1853_p010_l02_11_edt.webp",
      explain: "Initial l-hook on light Pee (pl-) + 1st-pos 'ee' dot + final circle-s."
    },
    {
      word: "deliver",
      strokes: "Dee + El + Vee [grammalogue]",
      source: "Job Smith 1853 Prayer, p010_l02 #14-#15",
      ink: "byu_job_smith_1853_p010_l02_14_15_ink.webp",
      edt: "byu_job_smith_1853_p010_l02_14_15_edt.webp",
      explain: "Heavy vertical Dee + upward El curve + heavy downward Vee curve."
    },
    {
      word: "Carried",
      strokes: "Kay + Ray + Dee + vowel dots",
      source: "Job Smith 1853, p007_l02 #5",
      ink: "byu_job_smith_1853_p007_l02_5_ink.webp",
      edt: "byu_job_smith_1853_p007_l02_5_edt.webp",
      explain: "Horizontal light Kay + upward 30-degree Ray + heavy downward vertical Dee."
    },
    {
      word: "exercises",
      strokes: "Kay + circle-s + Ray + large circle-ses",
      source: "Apostle Talmage 1924, tue10_l01 #4",
      ink: "talmage_1924_p050_tue10_l01_4_ink.webp",
      edt: "talmage_1924_p050_tue10_l01_4_edt.webp",
      explain: "Light Kay + small circle-s + upward Ray + large final ses-circle (-s-z)."
    },
    {
      word: "tennis",
      strokes: "Tee + 2nd-pos light dot + En + 3rd-pos light dot + circle-s",
      source: "Apostle Talmage 1927 Wimbledon, mon4_l04 #2a",
      ink: "talmage_1927_p090_mon4_l04_2a_ink.webp",
      edt: "talmage_1927_p090_mon4_l04_2a_edt.webp",
      explain: "Light vertical Tee + lower-dish En + final circle-s with clear vowel dots."
    }
  ];

  /* =========================================================================
     4. RENDER INTERACTIVE TRAINER INTO #pitman-trainer
     ========================================================================= */
  function initTrainer() {
    var root = document.getElementById("pitman-trainer");
    if (!root) return;
    var glyphBase = root.getAttribute("data-glyph-base") || "assets/glyphs/";

    var state = {
      tab: "consonants",
      edtMode: true,
      drillSource: "all",
      timed: false,
      timeLeft: 60,
      timerId: null,
      score: 0,
      total: 0,
      streak: 0,
      currentQ: null,
      answered: false,
      peekEdt: false
    };

    var mount = root.querySelector("#pt-stage");
    var tabs = root.querySelectorAll("[data-pt-tab]");
    var edtToggle = root.querySelector("#pt-edt-toggle");

    function buildPool() {
      var pool = [];
      if (state.drillSource === "all" || state.drillSource === "consonants") {
        CONSONANT_GROUPS.forEach(function (g) {
          g.items.forEach(function (it) {
            pool.push({
              kind: "consonant",
              promptHtml: consonantSVG(it, state.edtMode),
              label: it.name + " (" + it.sound + ")",
              detail: it.name + " is a " + it.weight + " stroke: " + it.dir + ".",
              key: "c_" + it.name
            });
          });
        });
      }
      if (state.drillSource === "all" || state.drillSource === "grammalogues") {
        PIONEER_GRAMMALOGUES.forEach(function (g) {
          pool.push({
            kind: "grammalogue",
            promptHtml: grammSVG(g.draw, state.edtMode),
            label: '"' + g.word + '" (' + g.strokes.replace(/\s*\[.*?\]/, "") + ")",
            detail: '"' + g.word + '" (' + g.pos + "): " + g.strokes + ". " + g.note,
            key: "g_" + g.word
          });
        });
      }
      if (state.drillSource === "all" || state.drillSource === "real_ink") {
        REAL_INK_DRILL.forEach(function (r) {
          pool.push({
            kind: "real_ink",
            inkSrc: glyphBase + r.ink,
            edtSrc: glyphBase + r.edt,
            source: r.source,
            label: '"' + r.word + '" (' + r.strokes + ")",
            detail: '"' + r.word + '" from ' + r.source + ". " + r.explain,
            key: "r_" + r.word
          });
        });
      }
      return pool;
    }

    function pickQuestion(prevKey) {
      var pool = buildPool();
      if (pool.length < 4) return null;
      var target = pool[Math.floor(Math.random() * pool.length)];
      var tries = 0;
      while (target.key === prevKey && tries < 8) {
        target = pool[Math.floor(Math.random() * pool.length)];
        tries++;
      }
      // Prefer distractors of the same kind so questions feel fair and educational
      var sameKind = pool.filter(function (p) { return p.kind === target.kind && p.key !== target.key; });
      var src = sameKind.length >= 3 ? sameKind : pool.filter(function (p) { return p.key !== target.key; });
      var distractors = [];
      var used = {};
      used[target.key] = true;
      while (distractors.length < 3 && src.length > distractors.length) {
        var cand = src[Math.floor(Math.random() * src.length)];
        if (!used[cand.key]) {
          used[cand.key] = true;
          distractors.push(cand);
        }
      }
      var options = [target].concat(distractors);
      for (var i = options.length - 1; i > 0; i--) {
        var j = Math.floor(Math.random() * (i + 1));
        var tmp = options[i];
        options[i] = options[j];
        options[j] = tmp;
      }
      return { target: target, options: options };
    }

    function stopTimer() {
      if (state.timerId) {
        clearInterval(state.timerId);
        state.timerId = null;
      }
    }

    function startSprint() {
      stopTimer();
      state.timed = true;
      state.timeLeft = 60;
      state.score = 0;
      state.total = 0;
      state.streak = 0;
      state.answered = false;
      state.peekEdt = false;
      state.currentQ = pickQuestion(null);
      state.timerId = setInterval(function () {
        state.timeLeft -= 1;
        var el = root.querySelector("#pt-timer-val");
        if (el) el.textContent = state.timeLeft + "s";
        if (state.timeLeft <= 0) {
          stopTimer();
          state.timed = false;
          renderDrill(true);
        }
      }, 1000);
      renderDrill(false);
    }

    function renderConsonants() {
      var html = CONSONANT_GROUPS.map(function (grp) {
        var cells = grp.items.map(function (it) {
          var wtCls = it.weight === "heavy" ? "pt-wt-heavy" : "pt-wt-light";
          return (
            '<div class="pt-specimen">' +
              consonantSVG(it, state.edtMode) +
              '<div class="pt-sp-name">' + esc(it.name) + ' <span class="' + wtCls + '">' + esc(it.weight) + "</span></div>" +
              '<div class="pt-sp-sound">' + esc(it.sound) + "</div>" +
              '<div class="pt-sp-dir">' + esc(it.dir) + "</div>" +
            "</div>"
          );
        }).join("");
        return (
          '<div class="pt-group">' +
            '<h4 class="pt-group-title">' + esc(grp.title) + "</h4>" +
            '<p class="pt-group-note">' + esc(grp.note) + "</p>" +
            '<div class="pt-grid">' + cells + "</div>" +
          "</div>"
        );
      }).join("");
      mount.innerHTML = html;
    }

    function renderModifiers() {
      var modCells = MODIFIERS.map(function (m) {
        return (
          '<div class="pt-mod-item">' +
            m.svg +
            '<div class="pt-mod-body">' +
              '<div class="pt-sp-name">' + esc(m.name) + "</div>" +
              '<div class="pt-mod-meaning">' + esc(m.meaning) + "</div>" +
              '<div class="pt-sp-dir">Example: ' + esc(m.example) + "</div>" +
            "</div>" +
          "</div>"
        );
      }).join("");

      var vowelRows = VOWELS_1852.map(function (v) {
        return (
          "<tr>" +
            "<td><strong>" + esc(v.pos) + "</strong></td>" +
            "<td>" + esc(v.hDot) + "</td>" +
            "<td>" + esc(v.lDot) + "</td>" +
            "<td>" + esc(v.hDash) + "</td>" +
            "<td>" + esc(v.lDash) + "</td>" +
          "</tr>"
        );
      }).join("");

      mount.innerHTML =
        '<div class="pt-group">' +
          '<h4 class="pt-group-title">Circles, Loops, Hooks, Halving &amp; Doubling</h4>' +
          '<p class="pt-group-note">Pitman compresses whole syllables into one continuous pen stroke using small circles, loops, hooks, and length rules.</p>' +
          '<div class="pt-mod-grid">' + modCells + "</div>" +
        "</div>" +
        '<div class="pt-group">' +
          '<h4 class="pt-group-title">The 1852 (9th Edition) 3-Position Vowel Scale</h4>' +
          '<p class="pt-group-note">In 1852 pioneer manuscripts (Job Smith, George D. Watt, Thomas Bullock), 1st position above the line carries <em>ee / ih</em> and 3rd position carries <em>ah / ae</em>. Isaac Pitman inverted 1st and 3rd place in his 1857/1858 10th Edition (used by Apostle James E. Talmage in 1924-1927).</p>' +
          '<div class="pt-table-wrap">' +
            '<table class="pt-vowel-tbl">' +
              "<thead><tr><th>Position on Stroke</th><th>Heavy Dot (Long)</th><th>Light Dot (Short)</th><th>Heavy Dash (Long)</th><th>Light Dash (Short)</th></tr></thead>" +
              "<tbody>" + vowelRows + "</tbody>" +
            "</table>" +
          "</div>" +
        "</div>";
    }

    function renderGrammalogues() {
      var rows = PIONEER_GRAMMALOGUES.map(function (g) {
        return (
          '<div class="pt-gramm-item">' +
            grammSVG(g.draw, state.edtMode) +
            '<div class="pt-gramm-body">' +
              '<div class="pt-gramm-head"><strong>' + esc(g.word) + '</strong> <span class="pt-pos-lbl">' + esc(g.pos) + "</span></div>" +
              '<div class="pt-gramm-strokes">' + esc(g.strokes) + "</div>" +
              '<div class="pt-sp-dir">' + esc(g.note) + "</div>" +
            "</div>" +
          "</div>"
        );
      }).join("");
      mount.innerHTML =
        '<div class="pt-group">' +
          '<h4 class="pt-group-title">Top 20 LDS Pioneer Grammalogues &amp; Shortforms</h4>' +
          '<p class="pt-group-note">These 20 high-frequency outlines account for a large share of every running page in 1850s Bullock, Watt, Job Smith, and Talmage manuscripts. Green line marks the ruled ledger baseline.</p>' +
          '<div class="pt-gramm-grid">' + rows + "</div>" +
        "</div>";
    }

    function renderDrill(sprintDone) {
      if (!state.currentQ) state.currentQ = pickQuestion(null);
      var q = state.currentQ;
      var t = q.target;

      var promptBox = "";
      if (t.kind === "real_ink") {
        var imgSrc = state.peekEdt ? t.edtSrc : t.inkSrc;
        var cap = state.peekEdt ? "Red/Blue/Gold EDT shading (" + t.source + ")" : "Original manuscript ink (" + t.source + ")";
        promptBox =
          '<div class="pt-drill-specimen">' +
            '<img class="pt-drill-img" src="' + esc(imgSrc) + '" alt="Pitman manuscript glyph quiz specimen"/>' +
            '<div class="pt-drill-cap">' + esc(cap) + "</div>" +
            '<button type="button" class="pt-inline-btn" id="pt-peek-edt">' + (state.peekEdt ? "Show Original Ink" : "Peek EDT Shading") + "</button>" +
          "</div>";
      } else {
        promptBox =
          '<div class="pt-drill-specimen">' +
            '<div class="pt-drill-svg-wrap">' + t.promptHtml + "</div>" +
            '<div class="pt-drill-cap">' + (t.kind === "consonant" ? "Identify this 1852 Pitman consonant stroke" : "Identify this 1852 pioneer grammalogue on the green baseline") + "</div>" +
          "</div>";
      }

      var optHtml = q.options.map(function (o, idx) {
        var cls = "pt-opt-btn";
        if (state.answered) {
          if (o.key === t.key) cls += " is-correct";
          else if (state.chosenKey === o.key) cls += " is-wrong";
        }
        return (
          '<button type="button" class="' + cls + '" data-opt-key="' + esc(o.key) + '"' + (state.answered ? " disabled" : "") + ">" +
            '<span class="pt-opt-num">' + (idx + 1) + "</span>" +
            '<span>' + esc(o.label) + "</span>" +
          "</button>"
        );
      }).join("");

      var fbHtml = "";
      if (sprintDone) {
        var pct = state.total > 0 ? Math.round((100 * state.score) / state.total) : 0;
        fbHtml =
          '<div class="pt-feedback is-summary">' +
            "<strong>60-Second Sprint Complete:</strong> " + state.score + " / " + state.total + " correct (" + pct + "%). Click <em>Start 60s Sprint</em> to beat your score." +
          "</div>";
      } else if (state.answered) {
        var ok = state.chosenKey === t.key;
        fbHtml =
          '<div class="pt-feedback ' + (ok ? "is-ok" : "is-bad") + '">' +
            "<strong>" + (ok ? "Correct." : "Not quite.") + "</strong> " + esc(t.detail) +
            ' <button type="button" class="pt-next-btn" id="pt-next-q">Next Outline &rarr;</button>' +
          "</div>";
      }

      var srcButtons = [
        ["all", "Mixed Deck"],
        ["consonants", "24 Consonants"],
        ["grammalogues", "20 Grammalogues"],
        ["real_ink", "Real Manuscript Crops"]
      ].map(function (pair) {
        var sel = state.drillSource === pair[0] ? " is-active" : "";
        return '<button type="button" class="pt-sub-btn' + sel + '" data-drill-src="' + pair[0] + '">' + pair[1] + "</button>";
      }).join("");

      mount.innerHTML =
        '<div class="pt-drill">' +
          '<div class="pt-drill-bar">' +
            '<div class="pt-drill-sources">' + srcButtons + "</div>" +
            '<div class="pt-drill-stats">' +
              '<span>Score <strong>' + state.score + "/" + state.total + "</strong></span>" +
              '<span>Streak <strong>' + state.streak + "</strong></span>" +
              '<span>Timer <strong id="pt-timer-val">' + (state.timed ? state.timeLeft + "s" : "Practice") + "</strong></span>" +
              '<button type="button" class="pt-sprint-btn" id="pt-start-sprint">' + (state.timed ? "Restart 60s" : "Start 60s Sprint") + "</button>" +
            "</div>" +
          "</div>" +
          promptBox +
          '<div class="pt-opt-grid">' + optHtml + "</div>" +
          fbHtml +
          '<p class="pt-key-hint">Tip: Press keys 1-4 to answer, Enter for the next outline.</p>' +
        "</div>";

      mount.querySelectorAll("[data-drill-src]").forEach(function (btn) {
        btn.addEventListener("click", function () {
          state.drillSource = btn.getAttribute("data-drill-src");
          state.answered = false;
          state.peekEdt = false;
          state.currentQ = pickQuestion(null);
          renderDrill(false);
        });
      });

      var sprintBtn = mount.querySelector("#pt-start-sprint");
      if (sprintBtn) sprintBtn.addEventListener("click", startSprint);

      var peekBtn = mount.querySelector("#pt-peek-edt");
      if (peekBtn) {
        peekBtn.addEventListener("click", function () {
          state.peekEdt = !state.peekEdt;
          renderDrill(false);
        });
      }

      mount.querySelectorAll("[data-opt-key]").forEach(function (btn) {
        btn.addEventListener("click", function () {
          if (state.answered) return;
          state.answered = true;
          state.chosenKey = btn.getAttribute("data-opt-key");
          state.total += 1;
          if (state.chosenKey === state.currentQ.target.key) {
            state.score += 1;
            state.streak += 1;
          } else {
            state.streak = 0;
          }
          renderDrill(false);
        });
      });

      var nextBtn = mount.querySelector("#pt-next-q");
      if (nextBtn) {
        nextBtn.addEventListener("click", function () {
          var prev = state.currentQ ? state.currentQ.target.key : null;
          state.answered = false;
          state.peekEdt = false;
          state.currentQ = pickQuestion(prev);
          renderDrill(false);
        });
      }
    }

    function renderActiveTab() {
      tabs.forEach(function (b) {
        var on = b.getAttribute("data-pt-tab") === state.tab;
        b.classList.toggle("is-active", on);
        b.setAttribute("aria-selected", on ? "true" : "false");
      });
      if (state.tab !== "drill") stopTimer();
      if (state.tab === "consonants") renderConsonants();
      else if (state.tab === "modifiers") renderModifiers();
      else if (state.tab === "grammalogues") renderGrammalogues();
      else renderDrill(false);
    }

    tabs.forEach(function (btn) {
      btn.addEventListener("click", function () {
        state.tab = btn.getAttribute("data-pt-tab");
        renderActiveTab();
      });
    });

    if (edtToggle) {
      edtToggle.addEventListener("click", function () {
        state.edtMode = !state.edtMode;
        edtToggle.textContent = state.edtMode ? "Coloring: EDT Blue/Red (Switch to Ink)" : "Coloring: Natural Ink (Switch to EDT Blue/Red)";
        renderActiveTab();
      });
    }

    // Keyboard shortcuts when Flash Drill tab is active
    document.addEventListener("keydown", function (ev) {
      if (state.tab !== "drill") return;
      var tag = (ev.target && ev.target.tagName) ? ev.target.tagName.toLowerCase() : "";
      if (tag === "input" || tag === "textarea") return;
      if (!state.answered && ev.key >= "1" && ev.key <= "4") {
        var idx = parseInt(ev.key, 10) - 1;
        var btns = mount.querySelectorAll("[data-opt-key]");
        if (btns[idx]) btns[idx].click();
      } else if (state.answered && ev.key === "Enter") {
        var nb = mount.querySelector("#pt-next-q");
        if (nb) {
          ev.preventDefault();
          nb.click();
        }
      }
    });

    renderActiveTab();
  }

  /* =========================================================================
     5. GLYPH LIGHTBOX (Click any cropped glyph thumbnail in breakdown tables)
     ========================================================================= */
  function initGlyphLightbox() {
    var modal = document.getElementById("glyph-lightbox");
    if (!modal) {
      modal = document.createElement("div");
      modal.id = "glyph-lightbox";
      modal.className = "glyph-lightbox";
      modal.setAttribute("role", "dialog");
      modal.setAttribute("aria-modal", "true");
      modal.setAttribute("aria-label", "Cropped Pitman glyph inspector");
      modal.hidden = true;
      modal.innerHTML =
        '<div class="glb-panel">' +
          '<div class="glb-head">' +
            '<div><span class="glb-num" id="glb-num"></span> <strong class="glb-word" id="glb-word"></strong></div>' +
            '<button type="button" class="glb-close" id="glb-close" aria-label="Close glyph inspector">&times; Close</button>' +
          "</div>" +
          '<div class="glb-views">' +
            '<figure class="glb-fig"><img id="glb-ink" alt="Original manuscript ink glyph"/><figcaption>Original Manuscript Ink (4x Zoom, green baseline)</figcaption></figure>' +
            '<figure class="glb-fig"><img id="glb-edt" alt="Red/Blue/Gold EDT stroke thickness glyph"/><figcaption>2x Sub-Pixel EDT Shading (Red = Heavy, Blue = Light, Gold = Vowels/Loops)</figcaption></figure>' +
          "</div>" +
          '<dl class="glb-meta">' +
            "<div><dt>Official 1852 Pitman Stroke Name(s)</dt><dd id=\"glb-strokes\"></dd></div>" +
            "<div><dt>Observed EDT Evidence</dt><dd id=\"glb-obs\"></dd></div>" +
            "<div><dt>Legal Candidates</dt><dd id=\"glb-cands\"></dd></div>" +
            "<div><dt>Source Line</dt><dd id=\"glb-src\"></dd></div>" +
          "</dl>" +
        "</div>";
      document.body.appendChild(modal);
    }

    var elNum = modal.querySelector("#glb-num");
    var elWord = modal.querySelector("#glb-word");
    var elInk = modal.querySelector("#glb-ink");
    var elEdt = modal.querySelector("#glb-edt");
    var elStrokes = modal.querySelector("#glb-strokes");
    var elObs = modal.querySelector("#glb-obs");
    var elCands = modal.querySelector("#glb-cands");
    var elSrc = modal.querySelector("#glb-src");
    var closeBtn = modal.querySelector("#glb-close");
    var lastTrigger = null;

    function closeModal() {
      modal.hidden = true;
      document.body.style.overflow = "";
      if (lastTrigger && typeof lastTrigger.focus === "function") lastTrigger.focus();
    }

    document.addEventListener("click", function (ev) {
      var btn = ev.target && ev.target.closest ? ev.target.closest(".glyph-btn") : null;
      if (!btn) return;
      lastTrigger = btn;
      elNum.textContent = btn.getAttribute("data-num") || "";
      elWord.textContent = btn.getAttribute("data-word") || "";
      elInk.src = btn.getAttribute("data-ink") || "";
      elEdt.src = btn.getAttribute("data-edt") || "";
      elStrokes.textContent = btn.getAttribute("data-strokes") || "";
      elObs.textContent = btn.getAttribute("data-obs") || "";
      elCands.textContent = btn.getAttribute("data-cands") || "";
      elSrc.textContent = btn.getAttribute("data-src") || "";
      modal.hidden = false;
      document.body.style.overflow = "hidden";
      closeBtn.focus();
    });

    closeBtn.addEventListener("click", closeModal);
    modal.addEventListener("click", function (ev) {
      if (ev.target === modal) closeModal();
    });
    document.addEventListener("keydown", function (ev) {
      if (!modal.hidden && ev.key === "Escape") closeModal();
    });
  }

  function boot() {
    initTrainer();
    initGlyphLightbox();
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", boot);
  } else {
    boot();
  }
})();

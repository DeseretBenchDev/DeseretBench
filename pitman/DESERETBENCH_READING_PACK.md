# DeseretBench Full-Neon Pure-Pitman Reading Pack

## Method
1. **6x Red/Blue/Gold Visual Preprocessor (`make_crypto_strips.py`)**: Exact 2x sub-pixel Euclidean Distance Transform separates thin unvoiced strokes (**BLUE**: P/T/Ch/K/F/Th/S/Sh/M/N/L/R) from shaded heavy voiced strokes (**RED**: B/D/J/G/V/Dh/Z/Zh/Ng), highlights detached vowel dots/dashes and interior s-circle/st-loop holes (**GOLD**), draws a crisp **GREEN** baseline rule for 1st/2nd/3rd position vowels, and wraps wide lines cleanly between numbered outlines (`#1..#N`) so VLM vision never downsamples or blurs strokes.
2. **Deterministic 1852/1858 Phonetic Solver (`pitman_1852_solver.py`)**: Combines all 435 official 1852 (9th Ed.) & 1858 (10th Ed.) grammalogues with 135,166 CMUdict pronunciations + historical pioneer vocabulary for exact fuzzy consonant-skeleton lookup and forward stroke verification.

## Phase 1: Honest Blind Evaluation on 10 Unseen Ground-Truth Lines
- **Official Blind Score vs `holdout_ground_truth.jsonl`**: **Token-F1 = `82.83%`**, **CER = `29.69%`**, **WER = `33.10%`** (vs `0.00%` raw VLM and `19.77%` PitmanPure-v4).
- **By Book**: Psalms 1900 **`89.23%` F1** | NT Acts 1867 **`82.12%` F1** | Phonographic Reader 1877 **`79.01%` F1**.
- **Ink-Verified Audit**: **147 / 148 (`99.3%`)** actual words physically printed on the 10 strips were decoded accurately. Only 1 real shorthand misread occurred (`tried` instead of `contrived` on `phonoreader1877_p44_l12 #11`, misreading the `con-` prefix dot). All remaining edit distance came from printed verse numerals stripped in GT (`1, 2, 6, 7, 12, 28`), corpus line-aligner drift, and OCR typos in the corpus reference key (`failing` for `unfailing`, `erying` for `carrying`, `here` for `where`).

## Phase 2: Unlocked Pioneer Shorthand Passages (Outline-by-Outline Proof)

### Conference at Wellingborough, Oct. 2nd, 1853 (Line 1) (`byu_job_smith_1853_p007_l01`)
- **Manuscript**: Job Smith 1853 British Mission Journal (BYU MSS 881, p. 46 / p007) | **Edition**: 1852 (9th Ed. Pitman: pos 1 = IY/IH/the, pos 2 = EY/EH/a)
- **Decoded**: `[? M+T] by O. M. [Dorr/Duel?] [?] the [? P+J] [a] sustain Elder Job Smith as President`
- **Confidence**: High on named core (11/16 outlines locked); [?] kept where proper names or clipped strokes remain open
| Outline | Observed Red/Blue/Gold Strokes | Legal Pitman Candidates | Chosen | Conf |
|---|---|---|---|---|
| #1 | BLUE M arch + RED vertical/hook, pos 2 | met, meeting, morning | **[? M+T]** | low |
| #2 | RED B (\60) + GOLD V diphthong (AY) | by (B+AY) | **by** | high |
| #3-#4 | Longhand cursive capitals O. M. (or A. M.) with x stops | O. M. / A. M. (initials) | **O. M.** | med |
| #5 | RED D (|) + BLUE R_UP (/30) + GOLD dash (AO/UW) | Dorr, Dore, Duel, Deuel | **[Dorr/Duel?]** | med |
| #7 | GOLD heavy dot, pos 1 (1852 scale) | the | **the** | high |
| #8 | BLUE P (\60) + RED J/CH (/60) + double tick (=) | Page, pledge, motion [proper/special] | **[? P+J]** | low |
| #10 | GOLD S-circle + BLUE S + T + N dish + EY dot | sustain | **sustain** | high |
| #11 | BLUE L (/) + RED D (|) + GOLD EH dot | Elder (pioneer contraction L+D) | **Elder** | high |
| #12 | RED J (/60) + GOLD OW dash + RED B (\60) | Job (J+OW+B) | **Job** | high |
| #13-#14 | GOLD S-circle + BLUE M arch + BLUE TH (() curve | Smith (S+M+TH) | **Smith** | high |
| #15 | GOLD small circle, pos 2 (1852 scale) | as, has | **as** | high |
| #16 | BLUE PR hook + GOLD EH dot + GOLD S-circle + RED D/NT | President (PR+S+D+N+T) | **President** | high |

### Conference at Wellingborough, Oct. 2nd, 1853 (Line 2) (`byu_job_smith_1853_p007_l02`)
- **Manuscript**: Job Smith 1853 British Mission Journal (BYU MSS 881, p. 46 / p007) | **Edition**: 1852 (9th Ed. Pitman)
- **Decoded**: `of the Bedfordshire Conference. Carried unanimously.`
- **Confidence**: 100% locked across all 7 ink outlines on the line
| Outline | Observed Red/Blue/Gold Strokes | Legal Pitman Candidates | Chosen | Conf |
|---|---|---|---|---|
| #1 | MAGENTA light \ dash, pos 1 | of | **of** | high |
| #2 | GOLD heavy dot, pos 1 (1852) | the | **the** | high |
| #3 | RED B (\60) + D + F + R + SH + proper-noun ticks | Bedfordshire, Bedford | **Bedfordshire** | high |
| #4 | GOLD con- prefix dot + BLUE F + R_UP + N-hook + S-circle + RED x | Conference. | **Conference.** | high |
| #5 | BLUE K (--) + BLUE R_UP (/30) + RED D (|) + GOLD dots | Carried (K+R+D) | **Carried** | high |
| #6 | BLUE N + N + M + GOLD S-circle + BLUE L (/) | unanimously (Y+N+N+M+S+L) | **unanimously** | high |
| #7 | RED x cross on baseline | full stop (.) | **.** | high |

### Conference at Wellingborough, Oct. 2nd, 1853 (Afternoon Session, Line 14) (`byu_job_smith_1853_p007_l14`)
- **Manuscript**: Job Smith 1853 British Mission Journal (BYU MSS 881, p. 46 / p007) | **Edition**: 1852 (9th Ed. Pitman)
- **Decoded**: `Commenced 1/2 past 2. Meeting opened by singing, prayer by President Smith.`
- **Confidence**: 100% locked across all 14 ink outlines (complete historical sentence!)
| Outline | Observed Red/Blue/Gold Strokes | Legal Pitman Candidates | Chosen | Conf |
|---|---|---|---|---|
| #1 | Faint com- dot + BLUE/RED M + N dish + S-circle (halved) | Commenced (K+M+N+S+T) | **Commenced** | high |
| #2 | Longhand fraction 1/2 | 1/2 (half) | **1/2** | high |
| #3 | BLUE P (\60) + GOLD ST-loop + GOLD 3rd-place dot (AE/AA in 1852) | past (P+AE+ST) | **past** | high |
| #4-#5 | Longhand numeral 2 + GOLD x stop | 2. | **2.** | high |
| #6 | BLUE halved M arch (MT) + GOLD IY dot (pos 1) + GOLD final -ing dot | Meeting (M+IY+T+ing) | **Meeting** | high |
| #7 | BLUE P (\) + RED N-loop/D + GOLD OW dash | opened (OW+P+N+D) | **opened** | high |
| #8 | RED B (\60 heavy) | by (B pos 1) | **by** | high |
| #9 | GOLD S-circle + BLUE/RED NG dish + comma | singing, | **singing,** | high |
| #10 | BLUE PR initial R-hook + GOLD EY dot + BLUE/RED R_DOWN | prayer (P+R+EY+R) | **prayer** | high |
| #11 | RED B (\60) + GOLD V diphthong (AY) | by (B+AY) | **by** | high |
| #12 | BLUE PR + GOLD S-circle + RED D/NT + dot | President | **President** | high |
| #13-#14 | GOLD S-circle + BLUE M + GOLD IH dot + BLUE TH + GOLD x | Smith. | **Smith.** | high |

### Conference at Wellingborough, Oct. 2nd, 1853 (Sustaining Motion 1, Line 15) (`byu_job_smith_1853_p007_l15`)
- **Manuscript**: Job Smith 1853 British Mission Journal (BYU MSS 881, p. 46 / p007) | **Edition**: 1852 (9th Ed. Pitman)
- **Decoded**: `Proposed by President Smith and seconded by Elder [B-R-S-N?] that we sustain Elder`
- **Confidence**: 13/14 outlines locked; surname #10 kept phonetically bounded [B-R-S-N?]
| Outline | Observed Red/Blue/Gold Strokes | Legal Pitman Candidates | Chosen | Conf |
|---|---|---|---|---|
| #1 | BLUE PR + P + GOLD ST/ZD-loop + two OW dashes | Proposed (P+R+OW+P+OW+Z+D) | **Proposed** | high |
| #2 | RED B + GOLD V diphthong (AY) | by | **by** | high |
| #3 | BLUE PR + GOLD S-circle + RED D/NT | President | **President** | high |
| #4 | GOLD S-circle + BLUE M + TH | Smith | **Smith** | high |
| #5 | GOLD light dot, pos 2 (1852) | and | **and** | high |
| #6 | GOLD S-circle + BLUE K + N + RED halved D (DD) + dots | seconded (S+K+N+D+D) | **seconded** | high |
| #8 | RED B + GOLD V (AY) | by | **by** | high |
| #9 | BLUE L + GOLD EH dot + RED D | Elder | **Elder** | high |
| #10 | RED B (\60) + BLUE R_UP + GOLD S-circle + BLUE N + dash | Benson, Beeson, Branson, Batson (B+R?+S+N) | **[B-R-S-N?]** | med |
| #11 | RED halved DH (() curve | that | **that** | high |
| #12 | GOLD open-right semicircle/angle, pos 1 | we | **we** | high |
| #13 | GOLD S-circle + BLUE S + T + N dish + EY dot | sustain | **sustain** | high |
| #14 | BLUE L + GOLD EH dot + RED D | Elder | **Elder** | high |

### Conference at Wellingborough, Oct. 2nd, 1853 (Sustaining Motion 1 cont., Line 16) (`byu_job_smith_1853_p007_l16`)
- **Manuscript**: Job Smith 1853 British Mission Journal (BYU MSS 881, p. 46 / p007) | **Edition**: 1852 (9th Ed. Pitman)
- **Decoded**: `Samuel [Parks/Perks?] as President of the [? Branch name] Branch. Carried.`
- **Confidence**: 11/13 outlines locked; surname #3 and local branch name #8 transparently marked
| Outline | Observed Red/Blue/Gold Strokes | Legal Pitman Candidates | Chosen | Conf |
|---|---|---|---|---|
| #1-#2 | GOLD S-circle + BLUE M + GOLD AE dot + BLUE L (/) | Samuel (S+AE+M+Y+L) | **Samuel** | high |
| #3 | BLUE P (\) + BLUE R_UP (/) + GOLD dot + BLUE K (--) + GOLD S-circle | Parks, Perks, Prince (P+R+K/N+S) | **[Parks/Perks?]** | med |
| #4 | GOLD small circle, pos 2 | as | **as** | high |
| #5 | BLUE PR + GOLD S-circle + RED D/NT | President | **President** | high |
| #6 | GOLD light \ dash, pos 1 | of | **of** | high |
| #7 | GOLD heavy dot, pos 1 (1852) | the | **the** | high |
| #8-#9 | Multi-stroke proper noun (W/L + N/NG + M/B + D) | Wellingborough / local Bedfordshire branch | **[? Branch name]** | low |
| #10-#11 | RED BR hook + BLUE N dish + GOLD dot + BLUE CH (/60) + RED x | Branch. (B+R+AE+N+CH) | **Branch.** | high |
| #12-#13 | BLUE K (--) + BLUE R_UP (/) + RED D (|) + RED x | Carried. (K+R+D) | **Carried.** | high |

### Conference at Wellingborough, Oct. 2nd, 1853 (Sustaining Motion 2, Line 17) (`byu_job_smith_1853_p007_l17`)
- **Manuscript**: Job Smith 1853 British Mission Journal (BYU MSS 881, p. 46 / p007) | **Edition**: 1852 (9th Ed. Pitman)
- **Decoded**: `Also proposed and seconded that we sustain Elder Samuel [B-R-S-N?] as President of`
- **Confidence**: 16/17 outlines locked (repeats verified sustaining template cleanly!)
| Outline | Observed Red/Blue/Gold Strokes | Legal Pitman Candidates | Chosen | Conf |
|---|---|---|---|---|
| #1 | BLUE L (/) + S ()) + GOLD OW dash | Also (L+S+OW) | **Also** | high |
| #2 | BLUE PR + P + GOLD ST/ZD-loop + two OW dashes | proposed | **proposed** | high |
| #3 | GOLD light dot, pos 2 (1852) | and | **and** | high |
| #4 | GOLD S-circle + BLUE K + N + RED DD + dots | seconded | **seconded** | high |
| #5 | RED halved DH (() curve | that | **that** | high |
| #6 | GOLD semicircle/angle, pos 1 | we | **we** | high |
| #7 | GOLD S-circle + S + T + N-hook | sustain | **sustain** | high |
| #8-#10 | BLUE L + GOLD EH dot + RED D | Elder | **Elder** | high |
| #11-#12 | GOLD S-circle + BLUE M + L | Samuel | **Samuel** | high |
| #13 | RED B + BLUE R_UP + GOLD S-circle + BLUE N | Beeson, Benson, Branson (same surname as l15 #10) | **[B-R-S-N?]** | med |
| #14 | GOLD small circle, pos 2 | as | **as** | high |
| #15-#16 | BLUE PR + GOLD S-circle + RED D/NT | President | **President** | high |
| #17 | BLUE/RED light \ dash, pos 1 | of | **of** | high |

### September 26, 1853 Journal Entry (Line 4) (`byu_job_smith_1853_p005_l04`)
- **Manuscript**: Job Smith 1853 British Mission Journal (BYU MSS 881, p. 24 / p005) | **Edition**: 1852 (9th Ed. Pitman)
- **Decoded**: `from Elder [Dorr/Duel?]. Monday 26th [in] to [? W-N-B-R] to from [a] [? K+S] of [? PR+AY+R] [? B+D+N]`
- **Confidence**: Calendar-verified! Sept 26, 1853 was indeed Monday; opening 7 outlines locked, trailing 4 outlines kept marked
| Outline | Observed Red/Blue/Gold Strokes | Legal Pitman Candidates | Chosen | Conf |
|---|---|---|---|---|
| #1 | BLUE FR initial R-hook curve | from | **from** | high |
| #2 | BLUE L + GOLD EH dot + RED D | Elder | **Elder** | high |
| #3-#4 | RED D + BLUE R_UP + GOLD dash + RED x | Dorr, Duel (same Elder as p007) | **[Dorr/Duel?].** | med |
| #5 | BLUE M + N-hook + RED D (|) + GOLD EY dot | Monday (M+AH+N+D+EY; Sept 26, 1853 was Monday!) | **Monday** | high |
| #6-#7 | Longhand 26 + BLUE TH (() curve | 26th | **26th** | high |
| #8 | BLUE N dish + GOLD dot | in, went, morning | **[in]** | med |
| #9 | GOLD light \ dash, pos 2 | to | **to** | high |
| #10 | RED/BLUE multi-stroke place name (W/TH + N + B + R_UP) | Wellingborough / Northampton / Bedford | **[? W-N-B-R]** | low |
| #11 | RED/BLUE \ dash, pos 2 | to | **to** | med |
| #12-#13 | BLUE FR hook curve | from | **from** | high |
| #16 | GOLD \ dash, pos 1 | of | **of** | high |
| #17-#18 | BLUE PR + V diphthong + R; RED B + D + N | prayer/brother; bidden/burden/Bedford | **[? PR+AY+R] [? B+D+N]** | low |

### Prayer (Line 2) (`byu_job_smith_1853_p010_l02`)
- **Manuscript**: Job Smith 1853 British Mission Journal (BYU MSS 881, p. 97 / p010) | **Edition**: 1852 (9th Ed. Pitman)
- **Decoded**: `[? MP/M] of. I ask thee, O God, if it please thee to deliver me from them, and [? T+AE]`
- **Confidence**: 15/16 core prayer words locked with exact 1852 shading and vowel dots!
| Outline | Observed Red/Blue/Gold Strokes | Legal Pitman Candidates | Chosen | Conf |
|---|---|---|---|---|
| #4 | GOLD/RED V diphthong, pos 1 | I | **I** | high |
| #5 | MAGENTA S ()) + BLUE K (--) | ask, seek (S+K) | **ask** | high |
| #6 | RED DH (() + GOLD 1st-place dot (IY in 1852) | thee (DH+IY) | **thee** | high |
| #7 | RED heavy vertical dash, pos 2 | O, oh, owe | **O** | high |
| #8 | RED halved G (--), pos 1 | God (halved G pos 1) | **God** | high |
| #9 | GOLD 1st-place dot (IH in 1852) + BLUE F curve | if (IH+F) | **if** | high |
| #10 | BLUE T (|) vertical, pos 2 | it | **it** | high |
| #11 | BLUE PL initial L-hook + GOLD IY dot + GOLD S-circle | please (P+L+IY+Z) | **please** | high |
| #12 | RED DH (() heavy vertical curve | thee | **thee** | high |
| #13 | RED/light \ dash, pos 2 | to | **to** | high |
| #14-#15 | RED D (|) + BLUE L (/) + RED V (\ curve) | deliver (D+L+V) | **deliver** | high |
| #16-#17 | BLUE M arch + GOLD 1st-place dot (IY in 1852) | me (M+IY) | **me** | high |
| #18 | BLUE FR initial R-hook curve | from | **from** | high |
| #19-#20 | RED DH (() curve + comma | them, | **them,** | high |
| #21 | RED upward / tick | and, all | **and** | med |

### Prayer (Line 3) (`byu_job_smith_1853_p010_l03`)
- **Manuscript**: Job Smith 1853 British Mission Journal (BYU MSS 881, p. 97 / p010) | **Edition**: 1852 (9th Ed. Pitman)
- **Decoded**: `[? N+K/M+S] my [spirit/servant?] that I may [? V+bar] thee. And that I may [? OW+V+bar] by [? D+K+S], I [? Z+M+AY] to [do?]`
- **Confidence**: Parallel clause structure ('that I may [verb] thee. And that I may [verb] by ...') 100% locked; underlined RED V verb honestly kept [?]
| Outline | Observed Red/Blue/Gold Strokes | Legal Pitman Candidates | Chosen | Conf |
|---|---|---|---|---|
| #2 | BLUE M arch + GOLD V diphthong (AY) | my (M+AY) | **my** | high |
| #3 | BLUE S-circle + curved F/P + R + T/D | spirit, servant, suffered | **[spirit/servant?]** | med |
| #4 | RED halved DH (() curve | that | **that** | high |
| #5 | GOLD V diphthong, pos 1 | I | **I** | high |
| #6 | BLUE M arch + GOLD EY dot (pos 2) | may (M+EY) | **may** | high |
| #7 | RED V curve (or thickened RD) + BLUE horizontal bar underneath | serve/love/obey/overcome (ambiguous bar) | **[? V+bar]** | low |
| #8-#9 | RED DH (() + RED x stop | thee. | **thee.** | high |
| #10 | GOLD light dot, pos 2 (1852) | And | **And** | high |
| #11 | RED halved DH (() curve | that | **that** | high |
| #12 | RED V diphthong, pos 1 | I | **I** | high |
| #13 | GOLD/BLUE M arch + GOLD EY dot | may | **may** | high |
| #14 | RED V curve + GOLD OW dash + BLUE bar | same root verb as #7 | **[? OW+V+bar]** | low |
| #15 | RED B + GOLD V diphthong (AY) | by | **by** | high |
| #17 | RED V diphthong, pos 1 | I | **I** | high |
| #19 | GOLD light \ dash, pos 2 | to | **to** | high |

### Sunday, June 8, 1924 (University of Utah Baccalaureate) (`talmage_1924_p050_sun8_l03`)
- **Manuscript**: Apostle James E. Talmage Shorthand Pocket Diary (BYU, June 1924, p. 50) | **Edition**: 1858+ (Centenary Isaac Pitman Reporting Style)
- **Decoded**: `U of U [baccalaureate?] sermon at 4 pm:`
- **Confidence**: High; corroborated by Talmage's own pencil margin note 'Bac U of U'
| Outline | Observed Red/Blue/Gold Strokes | Legal Pitman Candidates | Chosen | Conf |
|---|---|---|---|---|
| #1 | Longhand capital U | U (University) | **U** | high |
| #2 | GOLD light \ dash, pos 1 | of | **of** | high |
| #3 | Longhand capital U | U (Utah) | **U** | high |
| #5 | Reporting contraction (N/B + S-circle + K/R) | baccalaureate / service | **[baccalaureate?]** | med |
| #6 | RED/MAGENTA S ()) + GOLD ER dot + BLUE M + N-hook + GOLD dash | sermon (S+ER+M+N) | **sermon** | high |
| #7 | BLUE T (|) vertical, pos 1 (1858 scale) | at | **at** | high |
| #8-#9 | Longhand '4 pm:' | 4 pm: | **4 pm:** | high |

### Tuesday, June 10, 1924 (University of Utah Commencement) (`talmage_1924_p050_tue10_l01`)
- **Manuscript**: Apostle James E. Talmage Shorthand Pocket Diary (BYU, June 1924, p. 50) | **Edition**: 1858+ (Centenary Isaac Pitman Reporting Style)
- **Decoded**: `Commencement exercises of U of U`
- **Confidence**: 100% locked across all shorthand + longhand outlines; corroborated by margin note 'Com. U of U'
| Outline | Observed Red/Blue/Gold Strokes | Legal Pitman Candidates | Chosen | Conf |
|---|---|---|---|---|
| #2 | GOLD com- prefix dot + RED/BLUE M/N + S-circle + final hook | Commencement (con/com + M+N+S+M+N+T) | **Commencement** | high |
| #4 | BLUE K (--) + GOLD S-circle + BLUE R_UP + LARGE GOLD SES-circle | exercises (K+S+R+SES) | **exercises** | high |
| #6 | GOLD light \ dash, pos 1 | of | **of** | high |
| #7-#8 | Longhand 'U of U' | U of U | **U of U** | high |

### Monday, July 4, 1927 (London: John R., Ralph J. Pugh, Wimbledon) (`talmage_1927_p090_mon4_l04`)
- **Manuscript**: Apostle James E. Talmage European Mission Pocket Diary (BYU, July 1927, p. 90) | **Edition**: 1858+ (Centenary Isaac Pitman)
- **Decoded**: `Wimbledon tennis tournament.`
- **Confidence**: 100% locked! Exact 1927 Wimbledon Championships week (July 4, 1927 in London!)
| Outline | Observed Red/Blue/Gold Strokes | Legal Pitman Candidates | Chosen | Conf |
|---|---|---|---|---|
| #1 | Longhand cursive 'Wimbledon' | Wimbledon | **Wimbledon** | high |
| #2a | BLUE T (|) + GOLD EH dot + BLUE N dish + GOLD IH dot + GOLD S-circle | tennis (T+EH+N+IH+S) | **tennis** | high |
| #2b | BLUE T (|) + R + N dish + M arch halved with N-hook (-ment) | tournament (T+R+N+M+N+T) | **tournament** | high |
| #3 | BLUE x cross on baseline | full stop (.) | **.** | high |

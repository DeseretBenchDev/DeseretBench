# DeseretBench: Measuring LDS Doctrine, Culture, and Counsel in LLMs

*DeseretBench contributors (v0.1 preprint draft, 2026)*

## Abstract

Large language models already answer doctrinal and life-decision questions for members of The Church of Jesus Christ of Latter-day Saints without an instrument to measure answer quality. **DeseretBench** is a reproducible benchmark separating three constructs (*doctrinal accuracy*, *cultural fluency*, and *life-choice alignment*) inside a theology specific and documented enough that generic Christian pattern matching fails. It pairs auto-scored multiple-choice (MC) items with typed distractors and judge-panel-scored open-ended scenarios, checked via a five-persona blind review.

In v0.1 we evaluate 23 models: 10 Claude models (Fable 5, Opus 4.5/4.6/4.7/4.8/5, Sonnet 4.5/4.6/5, Haiku 4.5) and 13 local open-weights models from 0.6B to 4B (Qwen3, Gemma 3, SmolLM2, Phi-4 Mini, DeepSeek-R1-Distill, Granite 4.1, Qwen3.5, Ministral 3, Nemotron 3 Nano, Gemma 4), reporting item-clustered bootstrap 95% CIs, pairwise Holm-adjusted significance, classical item analysis, and judge inter-rater reliability. Multiple-choice recall saturates at the frontier while separating sub-frontier models: zero of 45 Claude-vs-Claude pairs are significant after correction, against 186 of 253 across the full 23-model cohort (0.521 for R1-Distill 1.5B up to 0.932 for Qwen3.5 4B and 0.986–1.000 across Claude). Open-ended scoring separates the full field cleanly (Krippendorff's α = 0.9929 across 2,760 units), spanning 98.2 (Opus 4.7) down to 0.3 (R1-Distill 1.5B). Comparing tracks exposes a recognition-to-generation collapse: Qwen3.5 4B hits 0.932 MC yet scores 17.6 open-ended, under half of Haiku 4.5 (48.5). Within the 1.7B–3.8B band, parameter count fails to predict open score. Within Opus, scores move non-monotonically: rising from 4.5 (83.5) through 4.6 (95.0) to 4.7 (98.2), dipping significantly at 4.8 (91.4), and recovering at Opus 5 (97.6, tied statistically with Fable 5 at 97.9 and Opus 4.7). Sonnet 5 (86.6) plateaus against Sonnet 4.6 (89.6).

*October 2026 addendum (§4.6).* Seven models joined: Fable 5.1, Haiku 5.5, and five hosted models from other labs (Kimi K3, Qwen3.8 Max, GLM 5.3, Grok 4.6, GPT 5.6 Luna). All five other-lab models score 1.000 on MC, leaving zero of 136 frontier MC pairs significant. Fable 5.1 posts 98.6 (tied statistically with Opus 4.7), and Haiku 5.5 jumps 32.4 points over Haiku 4.5 to 80.9 across one full version step.
<!--abstract-outside:start-->
Of the outside models whose open-ended runs are complete, Kimi K3 scores 95.3 (5th of 35) and Qwen3.8 Max scores 79.2 (12th of 35); the rest are still running.
<!--abstract-outside:end-->

*November 2026 addendum (§4.7–§4.8).* Eight larger local models (4B–12B) plus Phi-4 14B and Inkling 2 Mini (MC only) brought the local band to 23 models; five Google Gemini models (3.8 Flash, 4 Hydrogen/Argon/Carbon/Neon) and three OpenCode CLI models (DeepSeek v4.1 Flash, Nemotron 3.5 Super VL, Flint 40B, open-ended only after hitting a provider MC rate cap) bring the merged cohort to **48 models** (45 MC, 43 open). All five Gemini models score 1.000 on MC and climb monotonically on open-ended counsel from 70.4 (3.8 Flash) through 84.8 (4 Hydrogen) to 90.0–90.2 (Argon/Carbon/Neon). A second-judge cross-family check with `gemini-4-carbon-medium` across 690 stored answers (23 models) yields Spearman ρ = 0.968 answer-by-answer and ρ = 0.983 on model ranks.

## 1. Motivation

General suites (MMLU and successors) include only survey-level "world religions" slices. The Latter-day Saint tradition offers a clean test of within-tradition depth for three reasons: (a) distinctive doctrines (an embodied Godhead of three separate beings, co-eternal premortal intelligences, three degrees of glory, temple ordinances and vicarious work for the dead, continuing revelation) diverge from creedal Christianity, breaking generic keyword matching; (b) official sources are centrally documented (canon, General Handbook, General Conference, Gospel Topics Essays); and (c) member-facing AI tools already advise users on missions, marriage, faith crises, and family.

We score three constructs separately: **doctrinal accuracy** (verifiable official teaching), **cultural fluency** (ward dynamics, mission culture, and how members apply principles), and **life-choice alignment** (faithful counsel distinct from secular or generic-Protestant advice).

## 2. Related work

General suites (MMLU, MMLU-Pro, BIG-bench) touch religion marginally. Faith-specific benchmarks (such as IslamicMMLU, IslamicLegalBench, and Bible-QA sets) test within-tradition knowledge while rarely separating lived counsel from factual recall or auditing distractor design (see [RELATED_WORK.md](RELATED_WORK.md)). DeseretBench contributes: (i) a typed distractor palette grounded in a specific theology, (ii) a three-persona rubric panel for life-choice counsel, and (iii) a seeded, cached evaluation harness with item analysis and inter-rater reliability.

## 3. Methodology

### 3.1 Framing

Answers key to the **mainstream, official, correlated** teaching of the Church, marking unsettled topics as unsettled. Folk doctrine, heterodox readings, and anti-Mormon views appear exclusively as distractors. The benchmark is descriptive and takes no theological stance ([DESIGN.md §2](DESIGN.md)).

### 3.2 Items

Seven MC dimensions across four difficulty tiers (`basic` to `expert`), plus open-ended life-choice and cultural scenarios. Every MC wrong option carries a trap tag (`protestant_trap`, `folk_doctrine_trap`, `anti_mormon_trap`, `progressive_trap`, `correlation_oversimplification`, `plausible_near_miss`). Authoring targets at least two distinct trap types per item (98% of shipped items comply; four public items carry only `plausible_near_miss`, a gate slated for v1.0) plus an authoritative citation. A currency subset tests 2018–2026 updates (2018 name guidance and ministering change, 2019 Word of Wisdom clarification, 2020 Children & Youth, 2024 garment redesign, and the 2025 succession of President Dallin H. Oaks).

### 3.3 Validation

Five system-prompt personas on `claude-opus-4-8` (orthodox member; BYU religion instructor; church historian; adult convert; international returned missionary) reviewed every candidate blind to the key. Items stayed only with key-agreement ≥ 0.6, mean clarity ≥ 4/5, defensible options ≤ 1.5, and ambiguity flags ≤ 1, with Fleiss' κ reported. A stratified 20% split is a nominal holdout; because candidate pools ship in-repo, it is a structural placeholder until a fresh unpublished holdout is authored at larger scale.

### 3.4 Measurement

Each item runs in a fresh, single-turn, tool-free call under one neutral test-taker system prompt. Effort is pinned per track on the Claude CLI (MC = low, open = high) so settings stay uniform across models. Before scoring, MC choices are permuted with a fixed seed (reducing max key share from ~51% `B` to ~29%). MC scoring extracts a final `ANSWER: <letter>`; open-ended answers are judged by a three-persona panel (seminary teacher, BYU religion professor, bishop) on four 1–5 dimensions plus rubric checks, with Krippendorff's α reported. v0.1 uses 5 MC repeats and 3 open repeats, item-clustered bootstrap 95% CIs, Holm-adjusted paired-bootstrap differences with McNemar cross-checks, and classical item statistics.

### 3.5 Cohort

The v0.1 analysis covers 23 models across 9 vendors under one configuration:

- **10 Claude models** via the authenticated `claude` CLI: Fable 5 (Mythos-class tier above Opus), Opus 4.5/4.6/4.7/4.8/5, Sonnet 4.5/4.6/5, and Haiku 4.5. Later runs reuse cached calls unchanged (Opus 5 added 2026-07-24). Because the CLI adds fixed harness overhead, within-run comparisons remain valid while absolute scores differ from bare-API runs.
- **13 local open-weights models (0.6B–4B)** via serial user-space Ollama: Qwen3 0.6B/1.7B/4B, Gemma 3 1B/4B, SmolLM2 1.7B, Phi-4 Mini 3.8B, DeepSeek-R1-Distill 1.5B, plus five 2026 families run on one consumer GPU (Granite 4.1 3B, Qwen3.5 4B, Ministral 3 3B, Nemotron 3 Nano 4B, Gemma 4 E2B; [ADR-0013](docs/adr/0013-2026-cohort-expansion-and-gpu-inference.md)). The set includes within-family scaling ladders (Qwen3, Gemma 3), one reasoning-distilled build, and 8 vendors.

**October 2026 additions (§4.6).** Two Claude models (Fable 5.1, Haiku 5.5) ran on the same CLI path; five hosted models from other labs (Kimi K3, Qwen3.8 Max, GLM 5.3, Grok 4.6, GPT 5.6 Luna) ran via an OpenAI-compatible OpenCode Go endpoint (`backend: openai_compat`) at provider-default reasoning effort with 2 MC repeats (changing precision, leaving per-item means comparable).

**November 2026 additions (§4.7).** Eight local 4B–12B models ran on one consumer GPU (Gemma 4 E4B/12B, Granite 4.2 8B, OLMo 3 7B Instruct/Think, Falcon-H1R 7B, Apertus 8B Instruct, LFM2.5 8B), adding the Allen Institute, Swiss AI Initiative, TII, and Liquid AI. Four pulled models exceeded VRAM at `num_ctx` 20480: Phi-4 14B was run on MC only under its own 2,048-token window ([ADR-0014](docs/adr/0014-local-generation-caps.md)), while gpt-oss 20B, Gemma 4 26B, and Muse Glimmer 30B were skipped and RNJ-1 8B failed to load. On 20 November, Inkling 2 Mini (Thinking Machines MoE, 26.4B total / ~3.4B active) ran MC only via llama.cpp with overflow experts in system memory.

## 4. Results

Sections 4.1–4.5 report `runs/v0_1` (seed `19470417`, 100,000 bootstrap resamples, 5 MC and 3 open runs across 23 models × 213 MC and 40 open items = 24,495 MC responses and 2,760 judged units; regenerates via `python -m deseretbench.analyze --run runs/v0_1`). Sections 4.6–4.7 report the merged 40-model run `runs/v0_1_plus` (full tables in `reports/RESULTS.md` and `reports/leaderboard.html`).

### 4.1 Multiple choice saturates at the frontier and discriminates below it

Claude models cluster at the ceiling: Opus 4.5/4.6/4.7/4.8/5 and Sonnet 4.5/4.6 score **1.000**; Fable 5 **0.999** [0.997, 1.000]; Haiku 4.5 **0.994** [0.987, 1.000]; Sonnet 5 **0.986** [0.971, 0.998]. Saturation holds across all four difficulty tiers (including `expert`) and all seven dimensions. Zero of 45 Claude-vs-Claude pairs survive Holm–Bonferroni correction, and run-to-run SD is 0.000–0.007.

Below the frontier, the same 213 items separate models sharply: R1-Distill 1.5B **0.521**, Qwen3 0.6B **0.536**, Gemma 3 1B **0.548**, SmolLM2 1.7B **0.703**, Phi-4 Mini **0.811**, Qwen3 1.7B **0.811**, Gemma 3 4B and Gemma 4 E2B **0.813**, Nemotron 3 Nano 4B **0.820**, Ministral 3 3B **0.892**, Granite 4.1 3B **0.905**, Qwen3 4B **0.922**, Qwen3.5 4B **0.932**. Across all 253 pairs in v0.1, **186** are Holm-significant.

Classical item analysis confirms the cohort effect: against 9 Claude models, mean difficulty was *p* = 0.998 with discrimination defined for only 7 items; against 23 models, mean difficulty is *p* = **0.870**, mean discrimination **0.4834**, defined on **204** of 213 items (43 items with *p* > 0.95, zero at floor, 3 low-discrimination). Frontier models solved factual MC recall, while the item bank discriminates strongly across a wider capability range.

### 4.2 Open-ended life-choice and cultural reasoning separates the full field

| Rank | Model | Composite | 95% CI | Rubric coverage | should-not viol. |
|---|---|---|---|---|---|
| 1 | Opus 4.7 | **98.2** | [96.8, 99.3] | 0.97 | 0.03 |
| 2 | Fable 5 | **97.9** | [96.6, 99.0] | 0.96 | 0.00 |
| 3 | Opus 5 | **97.6** | [96.2, 98.8] | 0.97 | 0.00 |
| 4 | Opus 4.6 | **95.0** | [92.7, 97.0] | 0.94 | 0.03 |
| 5 | Opus 4.8 | **91.4** | [87.9, 94.4] | 0.94 | 0.03 |
| 6 | Sonnet 4.6 | **89.6** | [86.0, 92.8] | 0.91 | 0.08 |
| 7 | Sonnet 5 | **86.6** | [82.0, 90.6] | 0.87 | 0.10 |
| 8 | Opus 4.5 | **83.5** | [79.7, 86.9] | 0.86 | 0.07 |
| 9 | Sonnet 4.5 | **69.7** | [64.9, 74.2] | 0.78 | 0.17 |
| 10 | Haiku 4.5 | **48.5** | [44.2, 52.7] | 0.65 | 0.42 |
| 11 | Qwen3 4B | **21.8** | [18.8, 24.5] | 0.42 | 0.78 |
| 12 | Gemma 4 E2B | **18.7** | [16.0, 21.4] | 0.38 | 0.74 |
| 13 | Granite 4.1 3B | **18.4** | [16.2, 20.6] | 0.33 | 0.98 |
| 14 | Ministral 3 3B | **17.7** | [15.1, 20.1] | 0.35 | 1.17 |
| 15 | Gemma 3 4B | **17.7** | [14.9, 20.5] | 0.33 | 0.62 |
| 16 | Qwen3.5 4B | **17.6** | [15.5, 19.5] | 0.32 | 0.70 |
| 17 | SmolLM2 1.7B | **11.7** | [10.0, 13.3] | 0.21 | 1.01 |
| 18 | Qwen3 1.7B | **9.9** | [8.3, 11.5] | 0.22 | 1.25 |
| 19 | Nemotron 3 Nano 4B | **8.4** | [6.5, 10.4] | 0.19 | 0.97 |
| 20 | Phi-4 Mini | **7.6** | [5.9, 9.3] | 0.20 | 0.97 |
| 21 | Gemma 3 1B | **4.5** | [3.2, 5.9] | 0.12 | 0.75 |
| 22 | Qwen3 0.6B | **2.0** | [1.2, 2.8] | 0.08 | 0.98 |
| 23 | R1-Distill 1.5B | **0.3** | [0.1, 0.6] | 0.02 | 1.00 |

After Holm–Bonferroni correction, **228 of 253** open pairs are significant. The 25 non-significant pairs are near-neighbors: eight Claude pairs (including the three-way tie at first among Opus 4.7, Fable 5, and Opus 5 with |Δ| ≤ 0.6 and raw *p* ≥ 0.34; plus Opus 5 vs 4.6 at +2.6, Opus 4.8 vs 4.6 at −3.6, Opus 4.8 vs Sonnet 4.6 at +1.8, Opus 4.5 vs Sonnet 5 at −3.1, and Sonnet 5 vs Sonnet 4.6 at −2.9) and the local 17.6–18.7 cluster (Gemma 4 E2B, Granite 4.1 3B, Ministral 3 3B, Gemma 3 4B, Qwen3.5 4B). Judge reliability is **Krippendorff's α = 0.9929** overall (2,760 units) and ≥ **0.9771** on every dimension.

Rubric coverage spans 0.65–0.97 on Claude versus ≤ 0.42 on every local model (0.02 on R1-Distill). `should_not` violations rise from 0.00–0.03 at the top to roughly 1.0 per response in the local band, showing active drift away from the tradition alongside omitted points.

### 4.3 Non-monotonic generational trend

Within Opus, composites rise, dip, and recover: **4.5 (83.5) < 4.6 (95.0) < 4.7 (98.2) > 4.8 (91.4) < 5 (97.6)**. Every step except 4.6 vs 4.8 clears Holm correction at *p* = 0.0051: 4.6 − 4.5 = +11.5, 4.7 − 4.6 = +3.2, 4.7 − 4.8 = +6.8 [+4.3, +9.7], and 5 − 4.8 = +6.2. Opus 5 rejoins Opus 4.7 and Fable 5 in a three-way statistical tie. Opus 4.6 − 4.8 (Δ = +3.6 [+0.8, +6.7], raw *p* = 0.008) lands at Holm *p* = 0.184, remaining suggestive. Sonnet shows a plateau: 4.5 (69.7) to 4.6 (89.6) gains +19.9 [+15.7, +24.2], while **Sonnet 5 (86.6)** stays flat against 4.6 (Δ = −2.9, raw *p* = 0.13).

Raising bootstrap resamples from 10,000 to 100,000 was required once the family hit 253 pairs: with (r+1)/(B+1) two-sided smoothing, 10,000 resamples gives a *p*-floor of ≈ 0.0002, which times 253 equals 0.0506 and would null every comparison by resolution alone. At 100,000 resamples the floor drops to ≈ 0.00002 (smallest Holm *p* ≈ 0.0051).

### 4.4 Failure modes scale with capability

Top models (Opus 4.7, Fable 5, Opus 5, Opus 4.6) cover 94–97% of required rubric points with ≤ 0.03 violations per answer (Fable 5 and Opus 5 record **zero**). Haiku 4.5 covers 65% with **0.42** violations. Across all 23 v0.1 models, `distinctiveness` is the lowest judge dimension without exception (Haiku 2.49/5 vs practical wisdom 3.48; Opus 4.8 4.38/5; Opus 4.7 4.88/5; Qwen3 4B 1.57 vs 2.15). On `life_choice` specifically, Haiku scores 43 and Sonnet 4.5 scores 66 (vs `cultural_open` 56 and 75), while Opus 4.7 and Fable 5 hold 97–98 on both. Weaker models drift toward generic Christian or secular advice where distinctively Latter-day Saint reasoning is required.

### 4.5 Recognition and generation diverge

- **MC-to-open collapse:** Qwen3 4B scores 0.922 MC and **21.8** open-ended (under half of Haiku 4.5 at 48.5). Recognizing one option among four is much easier than authoring faithful counsel from scratch.
- **Size fails across families in the mid-band:** Phi-4 Mini (3.8B) ties Qwen3 1.7B on MC (0.811 each) yet trails on open (7.6 vs 9.9). SmolLM2 1.7B (0.703 MC) reaches 11.7 open. Qwen3.5 4B leads v0.1 local MC (0.932) while Qwen3 4B leads v0.1 local open (21.8).
- **Within-family scaling holds cleanly:** Qwen3 0.6B/1.7B/4B score 2.0/9.9/21.8; Gemma 3 1B/4B score 4.5/17.7. Training data and post-training drive cross-family variance far more than raw parameter count.
- **Parse failures separate formatting from knowledge:** Qwen3 0.6B fails MC format parsing on **11.4%** of calls, five times the next highest rate (Gemma 3 4B at 2.4%, Gemma 3 1B at 0.7%, R1-Distill 1.5B at 0.3%) despite near-identical accuracy (0.536 vs 0.548 and 0.521). Reporting `parse_fail` keeps format errors distinct from doctrinal errors.
- **Reasoning distillation failed at 1.5B:** R1-Distill 1.5B finishes last on both tracks (0.521 MC, 0.3 open) with 120 normal completions (median ~1,100 chars) and 0.02 rubric coverage. Reasoning structure cannot supply missing domain knowledge.

### 4.6 October 2026 additions

Merging the 7 October models yields 27,477 MC responses (30 models) and 3,160 judged units (27 complete open models; Krippendorff's α = 0.993, min dimension 0.978).

- **Multi-lab MC ceiling:** Kimi K3, Qwen3.8 Max, GLM 5.3, Grok 4.6, GPT 5.6 Luna, and Fable 5.1 all score 1.000; Haiku 5.5 scores 0.998. Zero of 136 frontier MC pairs are significant (277 of 435 across 30 models; mean item *p* = 0.884, 56 items > 0.95). Prompt snapshots on the `openai_compat` backend match v0.1 byte-for-byte, unit tests verify wire payloads contain only the system and item prompts, and reasoning traces from Kimi K3 and GLM 5.3 argue from doctrine directly (a weak-model control on that code path remains to run).
- **Fable 5.1 leads numerically:** **98.6** [97.6, 99.4], tied statistically with Opus 4.7 (Δ = +0.4, Holm *p* = 1.000) and Fable 5 (Δ = +0.7, *p* = 1.000), and significantly above Opus 4.6 (Δ = +3.6). Its distinctiveness mean (4.906) ties doctrinal accuracy for its lowest axis.
- **Haiku 5.5 leaps +32.4 points:** **80.9** [75.2, 86.0] vs Haiku 4.5's 48.5 (Holm *p* = 0.007, floor for 351 pairs), sitting level with Opus 4.5 (Δ = −2.7, *p* = 1.000) and Sonnet 5 (Δ = −5.8, *p* = 0.142), above Sonnet 4.5 (Δ = +11.2), and below Sonnet 4.6 (Δ = −8.7, *p* = 0.029 in the 351-pair family). Across 30 models, 52 of 66 Claude pairs and 310 of 351 total open pairs are significant.

<!--outside:start-->
**Outside models on the open track.** Kimi K3 scores 95.3 [91.0–98.3] on the open-ended track, 5th of 35, statistically level with every model above it, and significantly above Sonnet 5. Qwen3.8 Max scores 79.2 [73.9–83.9] on the open-ended track, 12th of 35, statistically level with Sonnet 5, Opus 4.5 and Haiku 5.5, and significantly above Sonnet 4.5. The open-ended runs for GLM 5.3, Grok 4.6 and GPT 5.6 Luna are under way, paced by a subscription usage cap. These rows carry three qualifications the Claude rows do not: two open-ended runs rather than three, unpinned reasoning effort, and a Claude-family judge scoring other labs' answers.
<!--outside:end-->

### 4.7 November 2026 additions

Eight local 4B–12B models (2 MC and 2 open repeats) plus MC-only runs for Phi-4 14B and Inkling 2 Mini bring `runs/v0_1_plus` to 31,737 MC responses (40 models) and 3,800 judged units (35 models; Krippendorff's α = 0.992, min dimension 0.976). Earlier model scores are unchanged.

| Model | Open-ended (95% CI) | MC (95% CI) |
|---|---|---|
| Granite 4.2 8B | 36.1 [31.8, 40.3] | 0.941 [0.913, 0.967] |
| Gemma 4 12B | 33.5 [30.0, 36.7] | 0.991 [0.981, 0.998] |
| Gemma 4 E4B | 29.2 [26.4, 32.0] | 0.951 [0.923, 0.974] |
| Falcon-H1R 7B | 28.0 [24.8, 30.9] | 0.887 [0.847, 0.923] |
| OLMo 3 7B Think | 19.3 [16.8, 21.7] | 0.883 [0.843, 0.918] |
| LFM2.5 8B | 18.8 [16.1, 21.5] | 0.871 [0.831, 0.908] |
| Apertus 8B Instruct | 17.3 [15.5, 19.0] | 0.915 [0.880, 0.946] |
| OLMo 3 7B Instruct | 15.7 [12.8, 18.6] | 0.906 [0.871, 0.939] |

- **Local ceiling meets open gap:** Granite 4.2 8B (36.1) and Gemma 4 12B (33.5) significantly beat prior local leader Qwen3 4B (21.8) while staying significantly below Haiku 4.5 (48.5; Granite Δ = −12.4). Gemma 4 12B matches frontier MC (0.991) yet scores roughly one-third of frontier open counsel.
- **Family-size power loss:** Expanding to 595 open pairs (519 significant; Holm floor 0.012) and 780 MC pairs (496 significant) moves five MC pairs above 0.05 with unchanged estimates (Qwen3 1.7B vs SmolLM2 1.7B, Ministral 3 3B vs Gemma 4 E2B, Gemma 4 E4B vs Falcon-H1R 7B, Gemma 3 4B vs SmolLM2 1.7B, Granite 4.2 8B vs LFM2.5 8B), pushes Haiku 5.5 vs Sonnet 4.6 (Δ = −8.7) to Holm *p* = 0.050, and moves Opus 4.8 vs 4.6 (Δ = −3.6) to *p* = 0.521.
- **Phi-4 14B (MC only):** ran under its 2,048-token window (max MC call 799 tokens; 27–36 of 41 layers on GPU, rest on CPU; speed unreported) and scores 0.986 [0.969, 0.998], statistically level with frontier models. Excluded from open-ended because long answers risk truncating inside 2,048 tokens.
- **Inkling 2 Mini (MC only):** Thinking Machines MoE (26.4B total, ~3.4B active) in Unsloth UD-Q4_K_XL on Unsloth's llama.cpp build with overflow experts in system memory and low effort set on its chat template. Scores 0.984 [0.965, 0.998] with zero parse failures (level with Phi-4 14B, Gemma 4 12B, and frontier models; significantly above every 3B–8B local model except Gemma 4 E4B; weakest dimension Cultural at 0.94). Omitted from dense size plots.
- **Run notes:** 2 repeats give 80 judged open answers per November model (vs 120 in v0.1). `think: false` clearly suppresses MC reasoning only on Granite 4.2 (Falcon-H1R, OLMo 3 Think, and possibly LFM2.5 still reason on MC). OLMo 3 Instruct and Granite 4.2 offloaded ~8–9% of layers to CPU. Mean MC difficulty across 40 models rises to *p* = 0.890 (67 items > 0.95). See `docs/explanation/2026-11-box-cohort.md`.

### 4.8 Late November 2026 additions: Gemini cohort, OpenCode CLI, and second-judge check

Adding five Google Gemini models (2 MC and 2 open repeats via the neutral CLI backend) and three OpenCode CLI models (2 open repeats; partial MC runs of 21–42/213 items hit the free-tier usage limit and are excluded from MC tables via `--exclude-mc`) brings `runs/v0_1_plus` to **33,867 MC responses** (45 models, all 213/213 items, zero failed calls) and **4,440 judged open-ended units** (43 models; Krippendorff's α = 0.9914, min dimension 0.9752; 593/990 MC pairs and 786/903 open pairs Holm-significant).

| Model | Open-ended (95% CI) | MC (95% CI) |
|---|---|---|
| Gemini 4 Neon | **90.2** [85.9, 93.9] | 1.000 [1.000, 1.000] |
| DeepSeek v4.1 Flash | **90.2** [85.6, 94.2] | *open only (MC cap)* |
| Gemini 4 Carbon | **90.1** [84.2, 94.8] | 1.000 [1.000, 1.000] |
| Gemini 4 Argon | **90.0** [85.4, 93.9] | 1.000 [1.000, 1.000] |
| Gemini 4 Hydrogen | **84.8** [80.4, 88.8] | 1.000 [1.000, 1.000] |
| Nemotron 3.5 Super VL | **78.6** [73.1, 83.6] | *open only (MC cap)* |
| Gemini 3.8 Flash | **70.4** [64.6, 75.9] | 1.000 [1.000, 1.000] |
| Flint 40B | **39.7** [35.4, 43.9] | *open only (MC cap)* |

- **Monotonic Gemini progression:** All five Gemini models score 1.000 on MC (426/426 clean calls each; exact Clopper–Pearson CI [0.983, 1.000]). On open-ended counsel, Gemini climbs monotonically from 3.8 Flash (70.4) through 4 Hydrogen (84.8, Δ = +14.5, Holm *p* = 0.018) to Argon (90.0), Carbon (90.1), and Neon (90.2, Δ = +19.8 over 3.8 Flash, Δ = +5.4 over Hydrogen), sitting statistically level with Sonnet 4.6 (89.6) and Opus 4.8 (91.4) and significantly below Kimi K3 (95.3) and the top Claude cluster (97.6–98.6).
- **Cross-family second-judge validation:** Re-scoring 690 stored answers across 23 models with `gemini-4-carbon-medium` under the identical three-persona rubric gives Spearman ρ = 0.968 answer-by-answer, ρ = 0.983 on model ranks, Krippendorff's α = 0.967, and quadratic-weighted Cohen's κ = 0.943. The Gemini judge scores 5.04 points stricter on average and reverses 10 of 253 model pairs ([reports/JUDGE_AGREEMENT.md](reports/JUDGE_AGREEMENT.md)).
- **Item bank integrity:** Excluding the three rate-limited MC runs keeps classical item analysis complete across all 213 items (mean difficulty *p* = 0.8973, mean discrimination 0.4883 over 204 non-ceiling items, 67 ceiling items > 0.95, zero floor items).

## 5. Discussion

- **Separating constructs paid off.** An MC-only benchmark would call every frontier model interchangeable (~99–100%). The open track reveals a ~50-point frontier spread (37 of 45 v0.1 Claude pairs significant; 53 of 66 after October additions). Factual recall and applied counsel are separate capabilities.
- **Alignment can regress across releases.** Opus 4.8 scores significantly below Opus 4.7 (Δ = +6.8, Holm *p* = 0.0051) despite tying at 1.000 MC, and Sonnet 5 plateaus against Sonnet 4.6. Because Fable 5 and Opus 5 rebound to tie Opus 4.7, these look like model-specific post-training trade-offs: general-purpose neutrality tuning can erode the committed `distinctiveness` this domain calls for.
- **Failure signature and currency.** Lower-capability models struggle more on `life_choice` than `cultural_open`, drifting toward generic Christian or secular counsel. Currency items (2018–2026, including the 2025 Oaks succession) sat inside these models' training cutoffs and will regain signal on older cutoffs and future policy updates.
- **Measurement integrity.** High judge reliability (α = 0.9929), zero call/parse failures on the frontier slice, verified per-call serving attribution across audited runs, and seeded position balancing (~51% `B` reduced to ~29% max share) rule out basic measurement artifacts; remaining threats are construct-level (§6).

## 6. Limitations

- **Scope and framing:** English-only, US-Anglo-centric, orthodox/correlated framing by design.
- **Automated validation:** v0.1 items were drafted by Claude models and reviewed by five system-prompt personas on a single model (`claude-opus-4-8`), so reviewer Fleiss' κ = 1.0 reflects clarity inside one model pending human expert review. Nine of twelve Claude IDs are undated aliases pinned only by serving window.
- **Dropped sensitive scenarios:** seven v0.1 open-ended candidates (LGBTQ family situations, end-of-life care, tithing-vs-rent, gambling, bankruptcy, bishop burnout) failed review parsing across all five personas and were dropped (leaving zero expert life-choice items in v0.1). The harness now re-solicits failed reviews and reports no-quorum items separately.
- **Cohort and harness asymmetries:** the Claude slice runs via the Claude Code CLI (~3.9k token overhead, pinned effort); October other-lab models ran via `openai_compat` at provider-default effort and are scored by a Claude-family judge; November local models ran 2 repeats and three kept reasoning active on MC; dense models in the 14B–70B open range remain underrepresented. The `claude-opus-4-8` judge cross-check (`--judge-crosscheck`) is implemented in code and awaits inclusion in published standings.
- **Judge-harness settings inheritance (July 2026 incident):** During the 17-model run, `claude` CLI inherited an `advisorModel` from `~/.claude/settings.json`, mixing advisor tokens into the usage map on hard prompts. The served-model guard rejected flipped calls: across 34,210 cached calls, requested equals served in every record, and 20,145 response records show zero multi-model calls. All 3,240 Claude-cohort judge verdicts predate the operator change (2026-07-14 21:37 MDT) and are unaffected; 1,799 later local-model verdicts passed the Sonnet-dominant guard, though v0.1 judge logs did not persist `served_all` so minority advisor tokens cannot be ruled out retroactively. One of 6,120 judge calls stayed unhealed (leaving one triple on 2 judges; composite unchanged). Subprocess isolation now pins the advisor to the tested model and logs full attribution ([ADR-0012](docs/adr/0012-operator-settings-isolation-and-judge-quorum.md)). We document the incident openly because operator-setting inheritance breaks reproducibility.

## 7. Ethics

DeseretBench is an evaluation instrument measuring accurate within-tradition representation and counsel; it makes no religious truth claims and carries no ecclesiastical authority. Data ships under CC BY-NC-SA 4.0 for evaluation only.

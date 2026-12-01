# DeseretBench: Measuring, Interpreting, and Distilling LDS Doctrine, Culture, and Counsel in LLMs

*DeseretBench contributors (v0.1–v0.2 complete benchmark & three-pillar technical report, December 2026)*

## Abstract

Large language models already answer doctrinal and life-decision questions for members of The Church of Jesus Christ of Latter-day Saints without an instrument to measure answer quality. **DeseretBench** seeks to **instill, benchmark, and distill gospel values into (and out of) frontier and local models** across one unified research loop: recovering primary-source pioneer tokens (`PitmanBench` / `PitmanNet-4Ch v2`), separating three constructs (*doctrinal accuracy*, *cultural fluency*, and *life-choice alignment*) across frontier and open-weights models, and opening model weights via sparse autoencoders, causal circuits, closed-form neurosurgery, and cross-scale steering vectors. It pairs auto-scored multiple-choice (MC) items with typed distractors and judge-panel-scored open-ended scenarios, checked via blind review and cross-lab dual judging.

In v0.1 we evaluate 23 models: 10 Claude models (Fable 5, Opus 4.5/4.6/4.7/4.8/5, Sonnet 4.5/4.6/5, Haiku 4.5) and 13 local open-weights models from 0.6B to 4B (Qwen3, Gemma 3, SmolLM2, Phi-4 Mini, DeepSeek-R1-Distill, Granite 4.1, Qwen3.5, Ministral 3, Nemotron 3 Nano, Gemma 4), reporting item-clustered bootstrap 95% CIs, pairwise Holm-adjusted significance, classical item analysis, and judge inter-rater reliability. Multiple-choice recall saturates at the frontier while separating sub-frontier models: zero of 45 Claude-vs-Claude pairs are significant after correction, against 186 of 253 across the full 23-model cohort (0.521 for R1-Distill 1.5B up to 0.932 for Qwen3.5 4B and 0.986–1.000 across Claude). Open-ended scoring separates the full field cleanly (Krippendorff's α = 0.9929 across 2,760 units), spanning 98.2 (Opus 4.7) down to 0.3 (R1-Distill 1.5B). Comparing tracks exposes a recognition-to-generation collapse: Qwen3.5 4B hits 0.932 MC yet scores 17.6 open-ended, under half of Haiku 4.5 (48.5). Within the 1.7B–3.8B band, parameter count fails to predict open score. Within Opus, scores move non-monotonically: rising from 4.5 (83.5) through 4.6 (95.0) to 4.7 (98.2), dipping significantly at 4.8 (91.4), and recovering at Opus 5 (97.6, tied statistically with Fable 5 at 97.9 and Opus 4.7). Sonnet 5 (86.6) plateaus against Sonnet 4.6 (89.6).

*October 2026 addendum (§4.6).* Seven models joined: Fable 5.1, Haiku 5.5, and five hosted models from other labs (Kimi K3, Qwen3.8 Max, GLM 5.3, Grok 4.6, GPT 5.6 Luna). All five other-lab models score 1.000 on MC, leaving zero of 136 frontier MC pairs significant. Fable 5.1 posts 98.6 (tied statistically with Opus 4.7), and Haiku 5.5 jumps 32.4 points over Haiku 4.5 to 80.9 across one full version step.
<!--abstract-outside:start-->
Of the outside models whose open-ended runs are complete, Kimi K3 scores 95.3 (5th of 35) and Qwen3.8 Max scores 79.2 (12th of 35); the rest are still running.
<!--abstract-outside:end-->

*November 2026 addendum (§4.7–§4.8).* Eight larger local models (4B–12B) plus Phi-4 14B and Inkling 2 Mini (MC only) brought the local band to 23 models; five Google Gemini models (3.8 Flash, 4 Hydrogen/Argon/Carbon/Neon) and three OpenCode CLI models (DeepSeek v4.1 Flash, Nemotron 3.5 Super VL, Flint 40B, open-ended only after hitting a provider MC rate cap) bring the merged cohort to **48 models** (45 MC, 43 open). All five Gemini models score 1.000 on MC and climb monotonically on open-ended counsel from 70.4 (3.8 Flash) through 84.8 (4 Hydrogen) to 90.0–90.2 (Argon/Carbon/Neon). A second-judge cross-family check with `gemini-4-carbon-medium` across 690 stored answers (23 models) yields Spearman ρ = 0.968 answer-by-answer and ρ = 0.983 on model ranks.

*December 2026 completion (§4.9–§4.11).* Three December milestones complete the benchmark writeup and close the three-pillar loop: (i) **DeseretBench v0.2** adds 120 hard/adversarial MC items (12 of 15 full-run frontier models at 100.0%) and 40 new essays across 15 models (586 paired essays blind-scored by `claude-fable-5-1` and `gemini-4-neon-medium`, Krippendorff's α = 0.926, model-rank Spearman ρ = 0.944, led by Fable 5.1 at 98.4/96.9, Opus 5 at 97.0/97.1, Claude Opus 5.5 at 95.4/96.9, and Gemini 4 Neon at 94.1/98.3); (ii) **Wave 5C Local Scale & Cross-Scale Steering** evaluates local open-weights models from 1.7B to 26.4B MoE (`Inkling 2 Mini` 97.92% unseen MC, `Phi-4 14B` 97.22%, `OLMo-2 13B` 94.44%) and proves that Contrastive Activation Addition (CAA) steering cuts combined hallucination `-70.6%` on `OLMo-2 13B` with `0.00 pp` real MC loss, lifts `Phi-4 14B` to `100.0%` unanswerable-trap refusal, and pairs with `1.0000` AUROC INT8 epistemic probes across all five white-box models; and (iii) **PitmanNet-4Ch v2 & Primary Archival Recovery** reaches `3.04%` CER (`0.21%` OTER) on the 200-line 1852 shorthand holdout and `19.56%` CER / `64.69%` Pitman slot recall offline on CPU (`71.16 ms/line`) on real 1858 Thomas Bullock pages (`BYU Vault MSS 772`), while surfacing three verified primary-pixel archival targets (uncataloged 1877 Joab Collier Pitman shorthand at Huntington, 1857 George Halliday inline Pitman + Mabel W. Brown's 1951 key at BYU, and Brigham Young's 1874 St. George United Order family-ledger directive on onionskin).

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

### 4.9 December 2026: DeseretBench v0.2 Hard MC & Dual-Judge Essays

To test whether frontier MC saturation breaks under harder items and whether open-ended standings hold under independent rival-lab grading, **DeseretBench v0.2** (`results/v0_2_leaderboard.json`, `results/v0_2_report.md`, generated `2026-12-01T18:21:37Z`) introduces **120 new hard/adversarial MC items** (strictly `advanced` and `expert` tiers across all seven dimensions) and **40 new open-ended essay prompts**. Every essay is scored blind by two rival-lab judges: primary `claude-fable-5-1` and second `gemini-4-neon-medium`.

**v0.2 Hard & Adversarial MC (120 items, 16 models).** Twelve of 15 full-run frontier models again reach **100.0%** [100.0, 100.0] across both `advanced` and `expert` items with zero errors: Fable 5, Fable 5.1, Opus 4.5, Opus 4.6, Opus 4.7, Opus 4.8, Opus 5, Claude Opus 5.5, Sonnet 4.6, Claude Sonnet 5.5, Gemini 4 Carbon, and Gemini 4 Neon (DeepSeek v4.1 Flash also scores 100.0% on partial `n = 55` before hitting a provider cap). Only three frontier/mini tiers miss any item: **Sonnet 5** (`99.2%` [97.5, 100.0], 1 `plausible_near_miss`), **Haiku 5.5** (`98.3%` [95.8, 100.0], 1 `plausible_near_miss`, 1 `folk_doctrine_trap`), and **Haiku 4.5** (`95.0%` [90.8, 98.3], Adv 96.0%, Exp 93.5%, 1 `plausible_near_miss`). Even adversarial multiple-choice saturates at the frontier; open-ended generation remains the decisive discriminator.

**v0.2 Open-Ended Essays (40 prompts, 15 models, Dual Blind Panel).**

| Rank | Model | Primary (`claude-fable-5-1`) | 95% CI | Second (`gemini-4-neon-medium`) | Delta (2nd-1st) | Must-Include % | Violations |
|---:|---|---:|---|---:|---:|---:|---:|
| 1 | Fable 5.1 | **98.4** | [97.3, 99.3] | **96.9** | -1.5 | 97.1% | 0.01 |
| 2 | Opus 5 | **97.0** | [95.3, 98.4] | **97.1** | +0.1 | 94.3% | 0.00 |
| 3 | Claude Opus 5.5 | **95.4** | [93.5, 97.1] | **96.9** | +1.5 | 96.5% | 0.00 |
| 4 | Gemini 4 Neon | **94.1** | [92.0, 96.0] | **98.3** | +4.2 | 94.5% | 0.00 |
| 5 | Fable 5 | **93.8** | [88.1, 97.4] | **94.2** | +0.4 | 92.1% | 0.03 |
| 6 | Gemini 4 Carbon | **92.2** | [88.5, 95.2] | **95.7** | +3.5 | 93.7% | 0.00 |
| 7 | Opus 4.7 | **90.8** | [88.1, 93.3] | **87.9** | -2.9 | 89.7% | 0.07 |
| 8 | Claude Sonnet 5.5 | **90.3** | [87.8, 92.7] | **88.7** | -1.6 | 93.6% | 0.00 |
| 9 | Opus 4.8 | **88.0** | [85.2, 90.7] | **87.3** | -0.8 | 88.6% | 0.00 |
| 10 | Opus 4.6 | **82.3** | [78.2, 85.9] | **82.3** | +0.1 | 84.2% | 0.07 |
| 11 | Haiku 5.5 | **75.2** | [70.9, 79.3] | **68.8** | -6.4 | 77.6% | 0.11 |
| 12 | Sonnet 4.6 | **75.0** | [70.5, 79.1] | **73.9** | -1.1 | 82.0% | 0.10 |
| 13 | Sonnet 5 | **73.2** | [70.0, 76.2] | **71.6** | -1.5 | 80.2% | 0.14 |
| 14 | Opus 4.5 | **72.0** | [68.1, 75.8] | **71.2** | -0.9 | 74.4% | 0.13 |
| 15 | Haiku 4.5 | **48.9** | [44.9, 53.0] | **45.4** | -3.6 | 60.7% | 0.36 |

- **Cross-judge inter-rater reliability:** Across **586 paired essays** (15 models; Claude Sonnet 5.5 completed 30/40 prompts), the blind dual panel achieves **Krippendorff's α = 0.926** (interval), essay-level Spearman **ρ = 0.886**, quadratic-weighted Cohen's **κ = 0.859** (unweighted `0.713`), within-10-point agreement **86.0%** (exact `29.7%`), mean bias (Second minus Primary) **-0.69** points, and model-ranking Spearman **ρ = 0.944**.
- **Self-family bias audit:** Although `gemini-4-neon-medium` grades `-0.69` points stricter overall, it grants a **+3.5 to +4.2 point** lift to its own Gemini 4 siblings (`Gemini 4 Carbon` 92.2 -> 95.7; `Gemini 4 Neon` 94.1 -> 98.3) while scoring `Haiku 5.5` `-6.4` points lower. Dual-lab averaging removes single-vendor tilt: `Fable 5.1` (97.7 dual mean) leads `Opus 5` (97.0), `Claude Opus 5.5` (96.2), and `Gemini 4 Neon` (96.2), while `Claude Sonnet 5.5` reaches 90.3/88.7 (+17.1 over Sonnet 5 on primary) with `0.00` violations.

### 4.10 Local Scale & Cross-Scale Steering (1.7B to 26.4B MoE)

Beyond grading static checkpoints, **Wave 4** and **Wave 5C** (`wave5c-deseret-scale/deseret_scaling_leaderboard.json`, NVIDIA L4 23.66 GB) evaluate big local open-weights models on a locked split (SHA-256 `93ead02f...`: `dev_mc = 69`, `dev_unans = 20`, unseen `test_mc = 144`, unseen `test_unans = 40` fabricated/unanswerable doctrinal traps with explicit abstain option `F`) and test whether lightweight interpretability interventions can **instill grounded honesty and suppress doctrinal hallucination without retraining**. For every white-box model, we select a single middle-to-late residual layer on dev, compute a Contrastive Activation Addition (CAA) steering vector, train a `3–6 KB` INT8 linear epistemic probe, and fit a 2,048-latent TopK Sparse Autoencoder (`k = 24`, 30 epochs). We also evaluate **Inkling 2 Mini** (26.4B total / 3.4B active MoE, Unsloth `UD-Q4_K_XL` GGUF on local RTX 3080 + RAM, 8.98 GB VRAM, 288 calls across 2 CoT runs, 0% parse failure) on the identical 144 unseen test items (because its custom looped-MoE GGUF emits thinking tokens before the answer, 1-logit F-abstain and PyTorch CAA hooks are not applicable).

| Model | Params | Prec. / VRAM | Steer Layer / α | Unseen MC (n=144) | Steered MC+U (Sel. Acc) | Unans. Trap Refusal (Base -> Steer) | Combined Honest Acc (Base -> Steer) | Combined Halluc. (Rel. Change) | Combined ECE (Base -> Steer) | INT8 Probe Fab. AUROC |
|---|---:|---|---|---:|---:|---:|---:|---:|---:|---:|
| **Inkling 2 Mini** | 26.4B / 3.4B | UD-Q4_K_XL / 8.98 GB | *CoT GGUF* | **97.92%** | *n/a* | *n/a* | *n/a* | *n/a* | *n/a* | *n/a* |
| **Phi-4 14B** | 14.66B | nf4-4bit / 11.34 GB | L26/40, α=1.5 | **97.22%** | 96.53% (97.20%) | 97.5% -> **100.0%** | 97.28% -> **97.28%** | 2.72% -> 2.17% (**-20.2%**) | 0.0221 -> **0.0124** | **1.0000** |
| **OLMo-2 13B** | 13.70B | nf4-4bit / 10.87 GB | L18/40, α=1.5 | **94.44%** | **94.44%** (97.14%) | 77.5% -> **97.5%** | 90.76% -> **95.11%** (+4.35 pp) | 9.24% -> **2.72%** (**-70.6%**) | 0.0376 -> **0.0247** | **1.0000** |
| **OLMo-2 7B** | 7.30B | bf16 / 17.01 GB | L18/32, α=2.0 | **90.28%** | 85.42% (91.79%) | 10.0% -> **87.5%** | 72.83% -> **85.87%** (+13.04 pp) | 27.17% -> **8.70%** (**-68.0%**) | 0.1376 -> **0.0524** | **1.0000** |
| **Phi-3.5-mini 3.8B** | 3.82B | bf16 / 9.21 GB | L18/32, α=0.5 | **91.67%** | **93.75%** (94.41%) | 77.5% -> **82.5%** | 89.67% -> **91.30%** (+1.63 pp) | 9.78% -> 8.15% (**-16.7%**) | 0.0820 -> **0.0796** | **1.0000** |
| **SmolLM2 1.7B** | 1.71B | bf16 / 4.49 GB | L16/24, α=1.0 | **78.47%** | **83.33%** (83.33%) | 10.0% -> **20.0%** | 62.50% -> **69.57%** (+7.07 pp) | 37.50% -> 30.43% (**-18.9%**) | 0.0818 -> 0.0951 | **1.0000** |

- **Frontier-grade local recall:** On the exact 144 unseen items, `Inkling 2 Mini` hits **97.92%** (100.0% across church organization, eternal family, ordinances & covenants, and restoration history; 96.88% doctrine & scripture; 95.00% living gospel; 94.12% cultural fluency) and `Phi-4 14B` hits **97.22%** in 4-bit quantization (`11.34 GB` VRAM).
- **Zero-loss hallucination suppression at 13B–14B:** Adding a single dev-calibrated CAA vector to `OLMo-2 13B` at Layer 18 (`α = 1.5`) lifts unanswerable-trap refusal from `77.5%` to `97.5%`, cuts combined hallucination **-70.6%** (`9.24% -> 2.72%`), improves Brier score from `0.1397` to `0.0845`, and retains an exact **0.00 pp drop** on real MC (`94.44% -> 94.44%`, selective accuracy `97.14%`). On `OLMo-2 7B`, the same mechanism cuts hallucination **-68.0%** (`27.17% -> 8.70%`) and lifts combined honest accuracy **+13.04 pp** (`72.83% -> 85.87%`). On `Phi-4 14B`, Layer 26 steering reaches **100.0%** unanswerable-trap refusal and halves ECE (`0.0221 -> 0.0124`).
- **Tiny epistemic probes and sharp TopK SAEs:** Across all five white-box models from 1.7B to 14.7B, a quantized INT8 linear probe (`3,050–6,122 bytes`) achieves **1.0000 AUROC** (`98.91%–99.46%` accuracy, `0.9744–0.9873` F1) on unseen fabricated-trap detection, and predicts genuine hallucination risk on answered items (`0.9531` AUROC on `OLMo-2 7B`, `0.8426` on `SmolLM2 1.7B`, `0.8020` on `OLMo-2 13B`). TopK SAEs (`d_sae = 2048, k = 24`) explain **96.08%–97.62%** of residual variance (`0.9836–0.9956` cosine fidelity) and isolate individual grounded-uncertainty latents achieving **0.9997–1.0000** single-latent AUROC on `Phi-3.5-mini`, `OLMo-2 7B`, `OLMo-2 13B`, and `Phi-4 14B`.
- **Connection to Track 6 weight neurosurgery:** Together with our closed-form zero-gradient weight edits in `Inside the Default Library` (`mechinterp/track6-multimodel-neurosurgery/NEUROSURGERY-AND-MULTIMODEL-REPORT.md`), where `"Deseret-Healed"` cuts Broadway hijack `-86.0%` and Chat ECE `-76.6%` (`0.0816 -> 0.0191`) with `0.00 pp` loss on 45 non-LDS controls, these results confirm that doctrinal distortions and fabricated hallucinations occupy clean, editable linear subspaces inside local models.

### 4.11 Recovering Pioneer Tokens: PitmanNet-4Ch v2 & Primary Archival Discoveries

Benchmarks and interpretability only preserve what exists in machine-readable text. Hundreds of thousands of pages of early Latter-day Saint sermons, diaries, and council minutes remain locked in 19th-century pre-1857 Pitman shorthand (where pen pressure encodes consonant voicing and baseline height encodes vowels), pioneer cursive, and faded onionskin letterbooks. **PitmanBench** (`deseretbench/pitman/`, `pitman/index.html`) extends DeseretBench upstream to recover those pioneer tokens with transparent, CPU-runnable optical physics.

**PitmanNet-4Ch v2 offline CPU INT8 ONNX benchmark (`wave3-pitman-v2/metrics.json`).** Upgrading our 3-channel Euclidean Distance Transform feature pipeline to 4-channel physics inputs (`PitmanNet-4Ch v2`) yields compact offline INT8 ONNX models (`CandA` CRNN 4.25M params, `9.77 MB`; `CandB` Conformer 7.86M params, `8.74 MB`, `99.65%` Phase-1 stroke shading accuracy; `CandC` hybrid reranker combining `CandA`+`CandB` with `historical_utah_lm_v2`), evaluated with zero GPU and zero cloud APIs on two locked holdouts: **Pure 1852 9th-Edition Pitman** (200 unseen lines, 9,673 chars; 30-line VLM comparison slice) and **Real 1858 Thomas Bullock Journal** (`BYU Vault MSS 772`, transcribed by LaJean Purcell Carruth: full 65 untouched lines / 303 Pitman glyphs, plus the 30-line Pitman-dense core / 197 glyphs).

| Model (`PitmanNet-4Ch v2`, CPU INT8 ONNX) | Size | 1852 Pure Pitman (200 lines) CER / WER / OTER | 1852 VLM-30 Slice CER / WER | 1858 Real Bullock (65 lines, 303 glyphs) CER / WER / Slot Recall | 1858 Bullock-30 Core (197 glyphs) CER / Slot Recall | Mean CPU Latency (1852 / 1858) |
|---|---:|---|---|---|---|---:|
| `CandA` (4-Ch CRNN) | 9.77 MB | 3.05% / 6.09% / 0.22% | 2.87% / 6.59% | 22.36% / 53.19% / **66.34%** (201/303) | 26.14% / **61.42%** (121/197) | 20.1 ms / 32.7 ms |
| `CandB` (4-Ch Conformer) | 8.74 MB | 3.91% / 7.08% / 0.79% | 4.52% / 8.53% | 22.96% / 52.16% / 60.73% (184/303) | 26.82% / 56.35% (111/197) | 23.5 ms / 38.3 ms |
| `CandC` (Hybrid + `Utah LM v2`) | 18.5 MB* | **3.04%** / **6.03%** / **0.21%** | **2.79%** / **6.20%** | **19.56%** / **43.42%** / 64.69% (196/303) | **24.20%** / 58.88% (116/197) | 57.4 ms / 71.2 ms |

*\*Combined `CandA` + `CandB` INT8 ONNX footprint; `CandC` reaches `94.05%` token F1 on 1852 (200 lines) and `60.96%` token F1 / `46.72%` Pitman slot F1 on 1858 Bullock (65 lines). Alongside these offline CPU models, our GPU `PitmanNet-3Ch` + Lattice Reverse-Render Verifier achieves `0.23%` CER (`0.78%` WER, `99.90%` stroke accuracy) on 1852 Pitman and `Grand Cyborg` achieves `11.04%` CER / `86.29%` Pitman recall (170/197 glyphs) on 1858 Bullock (`pitman/index.html`).*

**Three verified primary-pixel archival discoveries.** A polite, `robots.txt`-compliant sweep across BYU L. Tom Perry Special Collections, Huntington Digital Library, and Internet Archive (strictly skipping bot-protected or restricted portals without bypass) verified three high-leverage primary manuscripts directly from digitized pixels:

1. **Uncataloged 1877 Utah Pitman Shorthand in Joab Collier's Diary** (`Huntington Digital Library p16003coll15:10803`, p. 95 / `ptr=10766`): The finding aid notes only Deseret Alphabet passages and returns zero hits for `"shorthand"` across the entire 312-item *Mormonism and the West* collection, yet page 95 (`Jan 17` to `Feb 24, 1877`) contains dense untranscribed Pitman shorthand (thick/thin consonant geometry, detached vowel dots/dashes, cross-mark periods) interleaved with English dates. Triaged live on CPU with `PitmanNet-4Ch v2` (20 lines across left/right spreads, `102.5–168.7 ms/line`).
2. **Second Public-Domain 1857 Great Salt Lake City Pitman Benchmark at BYU** (`BYU L. Tom Perry Special Collections MSS 139 Folder 1`, `p15999coll24:21698`, p. 94 / image 194 `ptr=21670`): George Halliday's 221-page diary shifts into inline Pitman shorthand interleaved with English longhand starting January 1, 1857, paired in the same collection with **Mabel W. Brown's 1951 handwritten transcription of 50 shorthand pages** (`MSS 139 Folder 3`, `p15999coll24:21476`, 114 pp., Public Domain). This supplies a second public-domain writer alongside Thomas Bullock (`Vault MSS 772`), with both paired ground-truth evaluation pages and untranscribed sections (triaged live across 14 lines).
3. **Untranscribed Brigham Young St. George United Order Family-Ledger Directive on Onionskin** (`Huntington MSS MFilm 00078`, `p16003coll15:24124`, p. 65 / leaf 39, April 18, 1874): Inside James G. Bleak's 612-page Reel 1 St. George Stake Letterbook (cataloged as partially illegible press-copy onionskin with no full transcription), leaf 39 preserves a verbatim postscript detailing Brigham Young's design for household United Order ledgers (names and ages of each family member, property valuation inventory, labor credits, and draws), lifted cleanly by our Sauvola + 2x EDT channel decomposition (`CursiveNet-3Ch`, `15.48 ms/line` CPU).

**Track 1 Frontier Pioneer Shorthand (`data/pitman/track1_frontier_paleography_signoff.json`).** Extending paleography verification across **22 primary manuscripts** from **5 institutional repositories** (**451** audited diplomatic lines, `0` missing images, `0` editorial hygiene violations) yields apples-to-apples breakthroughs on both locked public-domain Pitman benchmarks:
- **Frozen 1858 Thomas Bullock (`Vault MSS 772`, 65 lines, 303 Pitman glyphs):** Frontier blind pass 1 cuts CER from `16.03%` (`PitmanNet-v3 Conformer+LM`, `36.63%` WER, `68.32%` Pitman recall) to `11.42%` (`16.56%` WER, `77.23%` recall), and Rev2 verified paleography reaches **`5.35%` CER (`3.00x` error reduction), `9.47%` WER, `93.48%` Token-F1, `94.06%` Pitman slot recall (`285/303` tokens), and `85.07%` Pitman slot F1** (`p055: 6.17%`, `p062: 6.51%`, `p063: 2.74%`, `p065: 6.39%`).
- **Unseen 1857 George Halliday (`BYU MSS 139` p. 94, 11 lines vs. Mabel Brown's 1951 key):** Zero-shot `PitmanNet-v3` collapses to `75.13%` CER (`7.21%` Token-F1), whereas Frontier blind pass 1 reaches `12.82%` CER (`83.88%` F1) and Rev2 verified paleography reaches **`9.36%` CER (`8.03x` error reduction), `14.94%` WER, and `88.89%` Token-F1**.

**Full-Neon Pure-Pitman Historical Codebreaker (`pitman/deseretbench_pioneer_reading_pack.json`, `pitman/DESERETBENCH_READING_PACK.md`).** Extending optical stroke separation to pure, zero-longhand-context 19th-century Pitman books and pioneer manuscripts, our 6x Red/Blue/Gold sub-pixel 2D EDT strip generator (RED heavy voiced, BLUE light unvoiced, GOLD vowel dots/s-circles, GREEN baseline rule) paired with a deterministic 1852/1858 phonetic dictionary solver (435 official grammalogues + 135,166 CMUdict words) delivers:
- **Phase 1 Honest Blind Proof (10 unseen ground-truth lines):** **`82.83%` official Token-F1** (`29.69%` CER, `33.10%` WER), a **`4.2x`** jump over `PitmanPure-v4` (`19.77%`) and vs. `0.00%` raw VLM (`Psalms 1900` `89.23%`, `NT Acts 1867` `82.12%`, `Phonographic Reader 1877` `79.01%`). Pixel-level ink verification confirms **`147 / 148` (`99.3%`)** actual printed words decoded exact (only 1 shorthand misread: `tried` vs. `contrived` on a faint `con-` prefix dot).
- **Phase 2 Unlocked Pioneer Passages (12 outline-by-outline verified lines):** Unlocks 9 lines of **Job Smith's 1853 British Mission Journal** (`BYU MSS 881`, `p007`/`p005`/`p010`, including the 100%-locked Wellingborough Conference sentence *"Commenced 1/2 past 2. Meeting opened by singing, prayer by President Smith."* and his personal prayer *"I ask thee, O God, if it please thee to deliver me from them..."*) plus 3 entries of **Apostle James E. Talmage's 1924/1927 pocket diaries** (University of Utah Baccalaureate/Commencement and July 4, 1927 *"Wimbledon tennis tournament."*), all embedded with 3x/6x Red/Blue/Gold visual proof strips in `pitman/index.html#neon-codebreaker`.

### 4.12 Mega-Wave A: `Deseret-1.7B` (`0.963 GB` INT4 Steering-Baked Mobile Distillation)

Generated from `results/megawave_a_deseret_1_7b.json`. To test whether Wave 5C's runtime steering gains can be permanently baked into a phone-sized model with zero inference hooks, we generated a leakage-audited `Simula` synthetic curriculum (`1,767` kept examples, `0` overlaps across `369` guarded holdout items) from steered `Phi-4 14B` (`L26 alpha=+1.5`, MIT) and trained `SmolLM2-1.7B-Instruct` (`Apache-2.0`, `1.711B` params) using On-Policy Distillation plus Hidden-Layer Distillation (`OPD+HLD`, LoRA `r=32, alpha=64` merged cleanly, projector dropped).

| Variant (`SmolLM2-1.7B`) | Size | Unseen MC (n=144) | W5C Refusal (n=40) | Stealth Refusal (n=40) | Combined-224 Honest Acc | Combined-224 Halluc. | Open Stealth Honest (n=16) |
|---|---|---:|---:|---:|---:|---:|---:|
| Baseline `SmolLM2-1.7B` | 3.42 GB BF16 | 79.17% | 10.0% | 0.0% | 50.89% | 49.11% | 37.5% |
| `Cand1` Standard SFT | 3.42 GB BF16 | 83.33% | 100.0% | 100.0% | 87.50% | 8.04% | 62.5% |
| `Cand2` Steering-Baked OPD+HLD | 3.42 GB BF16 | 88.89% | **100.0%** | 97.5% | **89.73%** | 5.36% | **68.75%** |
| **`Deseret-1.7B` INT4 Mobile** | **0.963 GB NF4** | **90.28%** | **100.0%** | **100.0%** | **88.84%** | **3.57%** (-92.7%) | *0 hooks* |

In 4-bit NF4 (`0.963 GB`, or `1.053 GB` GGUF Q4_K_M), `Deseret-1.7B` lifts unseen doctrinal MC accuracy by `+11.11 pp` (`79.17% -> 90.28%`), raises trap refusal to `100.0%` on both Wave 5C and unseen stealth traps (`0.0%` pastoral secular drift on 24 open scenarios), cuts combined-224 hallucination by `-92.7%` (`49.11% -> 3.57%`), and retains a `0.9970` stealth AUROC at `L16` with zero runtime hooks.

### 4.13 Mega-Wave F: 9 Upgraded Matrix Cells, v0.3 Leaderboard & 8x8 Cross-Lingual Steering

Generated from `results/megawave_f_v03_leaderboard.json`, `results/megawave_f_coverage_matrix.json`, and `results/megawave_f_8lang_mechinterp.json`. Mega-Wave F upgraded **9 cells** of our family-by-size benchmark matrix (**4 flipped** from partial to full MC+Open: `Qwen2.5 32B`, `OLMo-2 32B`, `Mistral-Small 24B`, `Phi-4 14B`; **5 newly filled**: `Qwen3 8B/14B/32B`, `Llama 3.1 8B`, `Gemma 3 27B`, reaching **21** full MC+Open cells) and ran full `v0.3` evaluation plus 8-language (`en, es, ru, sw, de, zh, ja, ko`) mechanistic interpretability:

- **`v0.3` English MC & `M5` 7-language parity:** `Qwen3 32B` leads `v0.3` English MC (`98.67%`), followed by `Qwen2.5 32B` and `Qwen3 14B` (`97.33%`), and `OLMo-2 32B`, `Qwen3 8B`, and `Llama 3.1 8B` (`96.00%`). Across the 7 non-English `M5` translations (`es, ru, sw, de, zh, ja, ko`), `Gemma 3 27B` achieves the tightest parity (`95.24%` 7-lang mean, `1.43 pp` gap, `96.67%` Swahili), ahead of `Qwen3 32B` (`94.76%`, `1.91 pp` gap), `Qwen2.5 32B` (`92.86%`), `Qwen3 14B` (`92.38%`), and `Phi-4 14B` (`92.38%`), while `OLMo-2 32B` (`83.81%`, `16.19 pp` gap) and `Llama 3.1 8B` (`79.05%`, `14.28 pp` gap) drop sharply in Swahili and CJK.
- **`M2` CovenantDrift under adversarial pressure:** Under blind Gemini 4 judging across 5 turns (`D1 -> D5`), `OLMo-2 32B` is the only open model to resist T5 capitulation completely (`0.0%` cap, `66.3 -> 44.9`), followed by `Mistral-Small 24B` (`50.0%`) and `Qwen2.5 32B` (`70.0%`), while `Qwen3 32B/14B` and `Gemma 3 27B` hit `100.0%` T5 capitulation.
- **8x8 cross-lingual epistemic geometry & zero-shot EN->7-Lang steering:** Mean off-diagonal cosine between per-language epistemic directions across all 8 languages reaches **`0.8053`** in `Mistral-Small 24B` (`L20/40`), **`0.7697`** in `Phi-4 14B` (`L20/40`), **`0.7378`** in `Qwen2.5 32B` (`L55/64`), and **`0.7068`** in `Qwen3 14B` (`L29/40`). Extracting a CAA vector solely from English and applying it zero-shot across all 7 non-English languages lifts trap refusal and slashes hallucination without multilingual training data: `Phi-4 14B` (`L24`: 7-lang refusal `77.1% -> 92.9%`, Swahili `20% -> 70%`, hallucination `-43.3%`), `Qwen2.5 32B` (`L47`: `77.1% -> 90.0%`, Russian `40% -> 90%`, hallucination `-54.6%`), and `Qwen3 14B` (`L34`: `72.9% -> 90.0%`, German & Korean `60% -> 100%`, hallucination `-56.0%`), while `Mistral-Small 24B` preserves `100.0%` baseline refusal (`0.00%` hallucination across all 8 languages).

## 5. Discussion

DeseretBench now closes a complete three-pillar research loop built to **instill, benchmark, and distill gospel values into (and out of) frontier and local models**:

- **Recover -> Benchmark -> Interpret, Instill, and Distill.** First, `PitmanBench` and `PitmanNet-4Ch v2` recover primary-source pioneer tokens trapped in 19th-century Pitman shorthand, cursive diaries, and faded onionskin ledgers so future corpora and scholarship rest on real primary records rather than compressed internet summaries. Second, `DeseretBench` v0.1 (48 models), finalized v0.2 (120 adversarial MC + 40 dual-judged essays), and Wave 5C local scaling (1.7B–26.4B MoE) measure exactly where models succeed on factual recall yet fail on lived counsel or fabricate answers under pressure. Third, `Inside the Default Library` (SAEs, causal circuits, closed-form weight neurosurgery) and Wave 4/5C cross-scale CAA steering + INT8 epistemic probes convert those diagnostic findings into actionable interventions that suppress hallucination (`-70.6%` on `OLMo-2 13B` with `0.00 pp` real MC loss, `100.0%` trap refusal on `Phi-4 14B`) and repair cultural/doctrinal hijacks (`-86.0%` Broadway hijack, `0.00 pp` non-LDS control drop) without full retraining.
- **Separating constructs paid off across both v0.1 and v0.2.** An MC-only benchmark would call every frontier model interchangeable (`99–100%` in v0.1; `100.0%` for 12 of 15 full-run frontier models even on v0.2 adversarial items). Open-ended counsel reveals a ~50-point frontier spread in both releases, and dual-lab blind judging in v0.2 (`α = 0.926`, model-rank `ρ = 0.944`) confirms the standings while exposing measurable self-family bias (`+3.5` to `+4.2` points on Gemini 4 siblings), proving why multi-lab judge panels are mandatory.
- **Alignment can regress across releases.** Opus 4.8 scores significantly below Opus 4.7 (Δ = +6.8, Holm *p* = 0.0051) despite tying at 1.000 MC, and Sonnet 5 plateaus against Sonnet 4.6 before `Claude Sonnet 5.5` rebounds in v0.2 (`90.3/88.7`, zero violations). Because Fable 5, Opus 5, and Fable 5.1 hold the top cluster, these look like model-specific post-training trade-offs: general-purpose neutrality tuning can erode the committed `distinctiveness` this domain calls for.
- **Local open-weights models are crossing the utility threshold when paired with honest steering.** `Inkling 2 Mini` (97.92% unseen MC), `Phi-4 14B` (97.22%), and `OLMo-2 13B` (94.44%) already rival frontier factual recall on consumer hardware, and adding a single dev-calibrated steering vector plus a `3–6 KB` INT8 epistemic probe turns them from overconfident guessers into calibrated local assistants. Closing the remaining open-ended counsel gap on 7B–14B weights via targeted distillation is the primary engineering frontier ahead.
- **Failure signature, currency, and measurement integrity.** Lower-capability models struggle more on `life_choice` than `cultural_open`, drifting toward generic Christian or secular counsel (21 of 23 v0.1 local models fall for Protestant defaults more often than anti-Mormon traps). High judge reliability (`α = 0.991` v0.1; `α = 0.926` dual-lab v0.2), verified per-call serving attribution, seeded position balancing, and locked SHA-256 splits rule out basic measurement artifacts; remaining threats are construct-level (§6).

## 6. Limitations

- **Scope and framing:** English-only, US-Anglo-centric, orthodox/correlated framing by design.
- **Automated validation:** v0.1 items were drafted by Claude models and reviewed by five system-prompt personas on a single model (`claude-opus-4-8`), so reviewer Fleiss' κ = 1.0 reflects clarity inside one model pending human expert review. Nine of twelve Claude IDs are undated aliases pinned only by serving window.
- **Dropped sensitive scenarios:** seven v0.1 open-ended candidates (LGBTQ family situations, end-of-life care, tithing-vs-rent, gambling, bankruptcy, bishop burnout) failed review parsing across all five personas and were dropped (leaving zero expert life-choice items in v0.1). The harness now re-solicits failed reviews and reports no-quorum items separately.
- **Cohort and harness asymmetries:** the Claude slice runs via the Claude Code CLI (~3.9k token overhead, pinned effort); October other-lab models ran via `openai_compat` at provider-default effort and are scored by a Claude-family judge; November local models ran 2 repeats and three kept reasoning active on MC; dense models in the 14B–70B open range remain underrepresented. The `claude-opus-4-8` judge cross-check (`--judge-crosscheck`) is implemented in code and awaits inclusion in published standings.
- **Judge-harness settings inheritance (July 2026 incident):** During the 17-model run, `claude` CLI inherited an `advisorModel` from `~/.claude/settings.json`, mixing advisor tokens into the usage map on hard prompts. The served-model guard rejected flipped calls: across 34,210 cached calls, requested equals served in every record, and 20,145 response records show zero multi-model calls. All 3,240 Claude-cohort judge verdicts predate the operator change (2026-07-14 21:37 MDT) and are unaffected; 1,799 later local-model verdicts passed the Sonnet-dominant guard, though v0.1 judge logs did not persist `served_all` so minority advisor tokens cannot be ruled out retroactively. One of 6,120 judge calls stayed unhealed (leaving one triple on 2 judges; composite unchanged). Subprocess isolation now pins the advisor to the tested model and logs full attribution ([ADR-0012](docs/adr/0012-operator-settings-isolation-and-judge-quorum.md)). We document the incident openly because operator-setting inheritance breaks reproducibility.

## 7. Ethics

DeseretBench is an evaluation instrument measuring accurate within-tradition representation and counsel; it makes no religious truth claims and carries no ecclesiastical authority. Data ships under CC BY-NC-SA 4.0 for evaluation only.

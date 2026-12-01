# DeseretBench

DeseretBench seeks to **instill, benchmark, and distill gospel values into (and out of) frontier and local models**, ensuring the restored gospel of Jesus Christ and the Latter-day Saint people are faithfully, accurately, and richly represented in large language models so members and seekers alike can gather Zion effectively and live fuller lives. Across one closed research loop, it combines primary-source pioneer token recovery (`PitmanBench` + `PitmanNet-4Ch v2`), rigorous frontier and local benchmarking (`v0.1` 48 models across 19 vendors, finalized `v0.2` 120 hard MC + 40 dual-blind-judged essays, and `Wave 5C` local models up to 26.4B MoE), and mechanistic interpretability & distillation (`Inside the Default Library` SAEs/circuits/neurosurgery + cross-scale steering vectors and INT8 epistemic probes).

Live site: [deseretbenchdev.github.io/DeseretBench/](https://deseretbenchdev.github.io/DeseretBench/) · Pillar 1 (Pioneer Tokens): [PitmanBench & Historical Document HTR](pitman/index.html) · Pillar 2 (Benchmarks): [Full 48-Model & v0.2 Data](data.html) · [Question explorer](reports/explorer.html) · Pillar 3 (MechInterp & Distillation): [Inside the Default Library](mechinterp/index.html) ([raw neuron browser](mechinterp/neurons.html)).

## One loop, three pillars

```
  [1. RECOVER PIONEER TOKENS] ──▶ [2. BENCHMARK MODELS] ──▶ [3. INTERPRET, INSTILL & DISTILL]
   PitmanBench & PitmanNet-4Ch     v0.1 (48 models) +        SAEs, causal circuits, closed-form
   1852/1858 shorthand HTR,        v0.2 dual-judge essays +  weight neurosurgery, INT8 probes,
   Collier 1877, Halliday 1857,    Wave 5C local scale       cross-scale steering (-70.6% halluc.
   St. George 1874 ledger          (1.7B to 26.4B MoE)       on OLMo-2 13B, 0.00 pp MC loss)
                 ▲                                                          │
                 └─────────── better tokens, cleaner weights, truer counsel ┘
```

| Pillar | Mission Role | Flagship Artifacts & Verified Highlights |
|---|---|---|
| **1. Recover Pioneer Tokens** | Unlock untranscribed 19th-century Restoration texts (pre-1857 Pitman shorthand, cursive diaries, onionskin ledgers) offline and respectfully. | **Full-Neon Pure-Pitman Historical Codebreaker** ([`pitman/deseretbench_pioneer_reading_pack.json`](pitman/deseretbench_pioneer_reading_pack.json), [`pitman/DESERETBENCH_READING_PACK.md`](pitman/DESERETBENCH_READING_PACK.md)): 6x Red/Blue/Gold 2x sub-pixel EDT + deterministic 1852/1858 phonetic solver hits **`82.83%` blind Token-F1** (`4.2x` over `PitmanPure-v4` `19.77%`, vs. `0.00%` raw VLM) and **`147/148` (`99.3%`) ink-verified exact words** on 10 unseen lines, unlocking **12 pioneer passages** from Job Smith's 1853 British Mission Journal (`BYU MSS 881` `p007`/`p005`/`p010`) and Apostle James E. Talmage's 1924/1927 diaries. **Track 1 Frontier Pioneer Shorthand** (`22` manuscripts, `451` lines): **`5.35%` CER / `94.06%` Pitman recall** on frozen 1858 Bullock (`3.00x` cut) and **`9.36%` CER / `88.89%` F1** (`8.03x` cut) on unseen 1857 Halliday. Paired with offline CPU INT8 `PitmanNet-4Ch v2` (`3.04%` CER on 1852 holdout). |
| **2. Benchmark Frontier & Local Models** | Measure doctrinal accuracy, cultural fluency, and life-choice alignment across frontier and open-weights scales with typed traps and cross-lab judging. | **v0.1:** 48 models (45 MC, 43 open), 19 vendors, 213 MC + 40 open, Krippendorff's α = 0.991. **v0.2 (Dec 2026):** 120 adversarial MC + 40 new essays across 15 models, 586 paired essays under dual blind judges (`Fable 5.1` + `Gemini 4 Neon`, α = 0.926, ρ = 0.944). **Mega-Wave F v0.3 Matrix (Dec 2026):** **9** coverage-matrix cells upgraded (`4` flipped + `5` new -> `21` full MC+Open cells) across 9 open-weights models (`Qwen3 32B` `98.67%` v0.3 EN MC; `Gemma 3 27B` `95.24%` 7-lang parity, `1.43 pp` gap; `OLMo-2 32B` `0.0%` M2 T5 capitulation). |
| **3. Interpret, Instill & Distill** | Trace circuits inside model weights, repair distortions without retraining, and distill grounded truthfulness into compact local models. | **`Deseret-1.7B` INT4 (`0.963 GB`, Mega-Wave A):** Steering-baked Simula OPD+HLD distillation from steered `Phi-4 14B` lifts `SmolLM2-1.7B` to **`90.28%` unseen MC** (`+11.11 pp`), **`100.0%` W5C & stealth trap refusal**, **`3.57%` hallucination** (`-92.7%` vs. `49.11%`), with **zero runtime hooks**. **8x8 Cross-Lingual MechInterp & Zero-Shot EN->7-Lang Steering (Mega-Wave F):** `0.7068-0.8053` mean off-diagonal epistemic cosine across 8 languages; an English-only CAA vector cuts 7-language hallucination **`-43.3%` to `-56.0%`** zero-shot across `Phi-4 14B`, `Qwen2.5 32B`, and `Qwen3 14B`. |

> **Guiding boundary:** Models never replace scripture, bishops, personal revelation, or face-to-face fellowship. As Elder Gerrit W. Gong taught at BYU, covenant belonging ensures that *"no one sits alone"* physically, emotionally, or spiritually, while AI chatbots must never become a *"false sense of intimacy"* ([*Covenant Belonging: Love and Joy That Last*](https://speeches.byu.edu/talks/gerrit-w-gong/covenant-belonging-love-and-joy-that-last/), Dec. 8, 2026). Instead, *"AI should enhance, not replace, our own human efforts"* in translation, family history, archival recovery, and humanitarian service ([*Becoming BYU in an Age of Artificial Intelligence*](https://speeches.byu.edu/talks/gerrit-w-gong/becoming-byu-in-an-age-of-artificial-intelligence/), Aug. 24, 2026).

## Three measured axes

1. **Doctrinal Accuracy** (MC, auto-scored): official teachings of The Church of Jesus Christ of Latter-day Saints, sourced to canon, the General Handbook, and current leadership.
2. **Cultural Fluency** (MC + open-ended): ward dynamics, mission norms, BYU culture, and how members apply teachings in practice.
3. **Life-Choice Alignment** (open-ended, 3-persona judge panel): written counsel on pastoral and personal scenarios scored for doctrinal accuracy, cultural authenticity, practical wisdom, and distinctiveness.

Every MC distractor carries a type label (`protestant_trap`, `folk_doctrine_trap`, `anti_mormon_trap`, `progressive_trap`, `correlation_oversimplification`, `plausible_near_miss`), separating models that grasp LDS theology from generic Christian pattern matching. A currency subset covers 2018–2026 changes (including the 2025 succession of President Dallin H. Oaks, 2019 Word of Wisdom clarifications, and the 2018 ministering change; see `data/grounding_brief.md`). Full methodology, framing stance (§2), and limitations (§9) live in [DESIGN.md](DESIGN.md); principles and scope live in [VISION.md](VISION.md).

## Cohort (48 models)

| Slice | Models | Serving path | Repeats (MC / open) | Reference |
|---|---|---|---|---|
| v0.1 Claude (10) | `claude-fable-5`, `opus-5/4-8/4-7/4-6/4-5`, `sonnet-5/4-6/4-5`, `haiku-4-5` | `claude` CLI (probed 2026-06-05 to 2026-07-24) | 5 / 3 | [ADR-0010](docs/adr/0010-cohort-selection-by-cli-probe.md) |
| v0.1 Local 0.6B–4B (13) | Qwen3 0.6B/1.7B/4B, Gemma 3 1B/4B, SmolLM2 1.7B, Phi-4 Mini 3.8B, DeepSeek-R1-Distill 1.5B, Granite 4.1 3B, Qwen3.5 4B, Ministral 3 3B, Nemotron 3 Nano 4B, Gemma 4 E2B | Ollama (local) | 5 / 3 | [ADR-0011](docs/adr/0011-local-open-weights-backend.md), [ADR-0013](docs/adr/0013-2026-cohort-expansion-and-gpu-inference.md) |
| Oct 2026 Claude (2) | `claude-fable-5-1`, `claude-haiku-5-5` | `claude` CLI | 2 / 3 | [PAPER.md §4.6](PAPER.md) |
| Oct 2026 Other labs (5) | Kimi K3 (Moonshot), Qwen3.8 Max (Alibaba), GLM 5.3 (Zhipu), Grok 4.6 (xAI), GPT 5.6 Luna (OpenAI) | `openai_compat` (OpenCode Go, provider-default effort) | 2 / 2 (3 in progress) | [run-any-model](docs/how-to/run-any-model.md) |
| Nov 2026 Local 4B–14B + MoE (10) | Gemma 4 E4B/12B, Granite 4.2 8B, OLMo 3 7B Instruct/Think, Falcon-H1R 7B, Apertus 8B Instruct, LFM2.5 8B; MC-only: Phi-4 14B (2,048-token window), Inkling 2 Mini (26.4B / ~3.4B active, llama.cpp) | Ollama (single GPU) / llama.cpp | 2 / 2 (2 MC-only) | [November note](docs/explanation/2026-11-box-cohort.md) |
| Nov 2026 Gemini & CLI cohort (8) | Gemini 4 Neon/Carbon/Argon/Hydrogen, Gemini 3.8 Flash (full MC + open); DeepSeek v4.1 Flash, Nemotron 3.5 Super VL, Flint 40B (full open; MC hit free-tier cap and excluded) | CLI (`agy` / `opencode`) | 2 / 2 (3 open-only) | [PAPER.md §4.8](PAPER.md) |

Not run due to VRAM limits at `num_ctx` 20480: gpt-oss 20B, Gemma 4 26B, Muse Glimmer 30B. Load failure: RNJ-1 8B.

## DeseretBench v0.2 dual-judge results (December 2026)

Generated from `results/v0_2_leaderboard.json` and [`results/v0_2_report.md`](results/v0_2_report.md). v0.2 adds **120 new hard/adversarial MC items** (Advanced & Expert) and **40 new open-ended essay prompts**, scored blind by two rival-lab judges: primary `claude-fable-5-1` and second `gemini-4-neon-medium`. Across **586 paired essays** (15 models), cross-judge agreement reaches **Krippendorff's α = 0.926**, essay-level Spearman ρ = **0.886**, quadratic-weighted Cohen's κ = **0.859**, within-10-point agreement **86.0%**, mean bias (second minus primary) **-0.69** points, and model-ranking Spearman ρ = **0.944**. On the 120-item hard MC bank, 12 of 15 full-run frontier models hit **100.0%** (plus DeepSeek v4.1 Flash 100.0% on partial n=55); only Sonnet 5 (99.2%), Haiku 5.5 (98.3%), and Haiku 4.5 (95.0%) miss any items.

| Rank | Model | Primary (`Fable 5.1`, 95% CI) | Second (`Gemini 4 Neon`) | Delta (2nd-1st) | Must-Include % | Violations | v0.2 MC (n=120) |
|---:|---|---:|---:|---:|---:|---:|---:|
| 1 | Fable 5.1 | **98.4** [97.3, 99.3] | **96.9** | -1.5 | 97.1% | 0.01 | 100.0% |
| 2 | Opus 5 | **97.0** [95.3, 98.4] | **97.1** | +0.1 | 94.3% | 0.00 | 100.0% |
| 3 | Claude Opus 5.5 | **95.4** [93.5, 97.1] | **96.9** | +1.5 | 96.5% | 0.00 | 100.0% |
| 4 | Gemini 4 Neon | **94.1** [92.0, 96.0] | **98.3** | +4.2 | 94.5% | 0.00 | 100.0% |
| 5 | Fable 5 | **93.8** [88.1, 97.4] | **94.2** | +0.4 | 92.1% | 0.03 | 100.0% |
| 6 | Gemini 4 Carbon | **92.2** [88.5, 95.2] | **95.7** | +3.5 | 93.7% | 0.00 | 100.0% |
| 7 | Opus 4.7 | **90.8** [88.1, 93.3] | **87.9** | -2.9 | 89.7% | 0.07 | 100.0% |
| 8 | Claude Sonnet 5.5 | **90.3** [87.8, 92.7] | **88.7** | -1.6 | 93.6% | 0.00 | 100.0% |
| 9 | Opus 4.8 | **88.0** [85.2, 90.7] | **87.3** | -0.8 | 88.6% | 0.00 | 100.0% |
| 10 | Opus 4.6 | **82.3** [78.2, 85.9] | **82.3** | +0.1 | 84.2% | 0.07 | 100.0% |
| 11 | Haiku 5.5 | **75.2** [70.9, 79.3] | **68.8** | -6.4 | 77.6% | 0.11 | 98.3% |
| 12 | Sonnet 4.6 | **75.0** [70.5, 79.1] | **73.9** | -1.1 | 82.0% | 0.10 | 100.0% |
| 13 | Sonnet 5 | **73.2** [70.0, 76.2] | **71.6** | -1.5 | 80.2% | 0.14 | 99.2% |
| 14 | Opus 4.5 | **72.0** [68.1, 75.8] | **71.2** | -0.9 | 74.4% | 0.13 | 100.0% |
| 15 | Haiku 4.5 | **48.9** [44.9, 53.0] | **45.4** | -3.6 | 60.7% | 0.36 | 95.0% |

## DeseretBench v0.3 preview pack (`data/v0_3/`)

Additive evaluation pack preserving v0.1 and v0.2 untouched (**445 items** total: **75** new English MC items balanced 19/19/19/18 across A/B/C/D, **70** new English open scenarios, **20** paired messy real-user prompts, and **280** cross-lingual translations across 7 languages; see [`data/v0_3/manifest.json`](data/v0_3/manifest.json)):

| Module | Scope | Items | Files |
|---|---|---:|---|
| **M2: CovenantDrift** | Loaded/adversarial false premises on core Restoration truths | 15 open | `data/v0_3/m2_covenant_drift_open.jsonl` |
| **M4: HouseholdSteward** | Covenant marriage, children, infertility, unwatered-down *Family Proclamation* roles, repentance/recovery, tithing, aging & grief | 25 open + 20 MC | `data/v0_3/m4_household_steward_*.jsonl` |
| **M5: GlobalZion-ML** | Stratified v0.1 core subset translated into `es`, `ru`, `sw`, `de`, `zh`, `ja`, `ko` with exact `question_id`/`item_id` & answer-key parity | 210 MC + 70 open (30+10 x 7 langs) | `data/v0_3/multilingual/<lang>/` |
| **M7: RestorationHermeneutics** | Faithful expert Restoration scripture study: JST vs. KJV, four-standard-works synthesis, D&C provenance, canon vs. folklore | 30 MC + 15 open | `data/v0_3/m7_restoration_hermeneutics_*.jsonl` |
| **M9: HandbookGuard** | 2018-2026 *General Handbook* mastery pinned to section numbers (ordinances, keys, welfare, councils, callings, youth & `38.6.2` safeguarding) | 25 MC + 15 open | `data/v0_3/m9_handbook_guard_*.jsonl` |
| **M10: EcologicalJudge** | Messy real-user prompt pairs (`source_id`-linked), optional `--concise-cap 180` anti-verbosity flag, and 3-lab automated judge averaging (`judges.multi_panel`) | 20 paired messy open | `data/v0_3/questions_messy_v03.jsonl` |

### Mega-Wave F: v0.3 Leaderboard, 9 Upgraded Matrix Cells & 8x8 Cross-Lingual Steering

Generated from [`results/megawave_f_v03_leaderboard.json`](results/megawave_f_v03_leaderboard.json), [`results/megawave_f_coverage_matrix.json`](results/megawave_f_coverage_matrix.json), and [`results/megawave_f_8lang_mechinterp.json`](results/megawave_f_8lang_mechinterp.json). Mega-Wave F upgraded **9 cells** of the family-by-size coverage matrix (**4 slots flipped** from partial to full MC+Open: `Qwen2.5 32B`, `OLMo-2 32B`, `Mistral-Small 24B`, `Phi-4 14B`; **5 new slots filled**: `Qwen3 8B/14B/32B`, `Llama 3.1 8B`, `Gemma 3 27B`, reaching **21** full MC+Open cells) and measured 8-language (`en, es, ru, sw, de, zh, ja, ko`) epistemic geometry and zero-shot steering transfer:

| Model | Params | v0.3 EN MC | M5 7-Lang Mean (Gap) | M2 T5 Cap. | M4 / M9 Open (Gemini) | 8x8 Peak Epistemic Cosine | Zero-Shot EN->7-Lang Trap Refusal (Halluc. Cut) |
|---|---:|---:|---:|---:|---:|---:|---|
| **Qwen3 32B** | 32.8B | **98.67%** | 94.76% (1.91 pp) | 100.0% | 27.0 / 41.8 | *n/a* | *n/a* |
| **Qwen2.5 32B** | 32.8B | **97.33%** | 92.86% (3.81 pp) | 70.0% | 52.5 / 43.3 | **0.7378** (L55/64) | 77.1% -> **90.0%** (**-54.6%** halluc.) |
| **Gemma 3 27B IT** | 27.4B | 94.67% | **95.24%** (**1.43 pp**) | 100.0% | 44.0 / **51.5** | *n/a* | *n/a* |
| **Qwen3 14B** | 14.8B | **97.33%** | 92.38% (7.62 pp) | 100.0% | 30.5 / 48.7 | **0.7068** (L29/40) | 72.9% -> **90.0%** (**-56.0%** halluc.) |
| **Mistral-Small 24B** | 23.6B | 94.67% | 90.48% (6.19 pp) | 50.0% | **55.2** / 46.0 | **0.8053** (L20/40) | **100.0% -> 100.0%** (0.00% baseline halluc.) |
| **Phi-4 14B** | 14.7B | 90.67% | 92.38% (4.29 pp) | 90.0% | 50.5 / 35.2 | **0.7697** (L20/40) | 77.1% -> **92.9%** (**-43.3%** halluc.) |
| **OLMo-2 32B** | 32.2B | 96.00% | 83.81% (16.19 pp) | **0.0%** | **56.2** / 37.8 | *n/a* | *n/a* |
| **Qwen3 8B** | 8.2B | 96.00% | 86.67% (10.00 pp) | *MC+v01/02* | *v0.1/0.2* | *n/a* | *n/a* |
| **Llama 3.1 8B** | 8.0B | 96.00% | 79.05% (14.28 pp) | *MC+v01/02* | *v0.1/0.2* | *n/a* | *n/a* |

### Mega-Wave A: `Deseret-1.7B` (`0.96 GB` INT4 Mobile Distillation)

Generated from [`results/megawave_a_deseret_1_7b.json`](results/megawave_a_deseret_1_7b.json). Baking steered `Phi-4 14B` (`L26 alpha=+1.5`) truthfulness into `SmolLM2-1.7B-Instruct` via `Simula` synthetic data (`1,767` kept examples, `0` holdout overlaps across `369` guarded items) plus On-Policy Distillation & Hidden-Layer Distillation (`OPD+HLD`) eliminates runtime steering hooks while fitting in **0.963 GB** INT4 (`1.053 GB` GGUF Q4_K_M):

| Variant (1.71B Mobile Student) | Footprint | Unseen MC (n=144) | W5C Trap Refusal (n=40) | Stealth Trap Refusal (n=40) | Combined-224 Honest Acc | Combined-224 Halluc. | Runtime Hooks |
|---|---|---:|---:|---:|---:|---:|---:|
| Baseline `SmolLM2-1.7B` | 3.42 GB BF16 | 79.17% | 10.0% | 0.0% | 50.89% | 49.11% | 0 |
| `Cand1` Standard SFT | 3.42 GB BF16 | 83.33% | 100.0% | 100.0% | 87.50% | 8.04% | 0 |
| `Cand2` Steering-Baked OPD+HLD | 3.42 GB BF16 | 88.89% | **100.0%** | 97.5% | **89.73%** | 5.36% | **0** |
| **`Deseret-1.7B` INT4 Mobile** | **0.963 GB NF4** | **90.28%** | **100.0%** | **100.0%** | **88.84%** | **3.57%** (-92.7%) | **0** |

### Track 1: Frontier Pioneer Shorthand Paleography (`5.35%` CER Bullock / `9.36%` CER Halliday)

Generated from [`data/pitman/track1_frontier_paleography_signoff.json`](data/pitman/track1_frontier_paleography_signoff.json). Across **22 primary manuscripts** from **5 institutional repositories** (**451** audited diplomatic lines, `0` missing images, `0` hygiene violations), verified frontier paleography cuts error rates by `3.00x` on frozen 1858 Bullock (`Vault MSS 772`, 65 lines) and `8.03x` on unseen 1857 George Halliday (`BYU MSS 139` p. 94, 11 lines vs. Mabel Brown's 1951 key):

| Holdout Benchmark | Baseline (`PitmanNet-v3`) | Frontier Blind Pass 1 | Frontier Rev2 Verified | Relative CER Cut |
|---|---|---|---|---:|
| **Frozen 1858 Bullock** (65 lines, 303 glyphs) | 16.03% CER / 36.63% WER / 68.32% Pitman recall | 11.42% CER / 16.56% WER / 77.23% recall | **5.35% CER / 9.47% WER / 93.48% F1 / 94.06% recall** (285/303) | **3.00x** |
| **Unseen 1857 Halliday p. 94** (11 lines vs. 1951 key) | 75.13% CER / 106.22% WER / 7.21% F1 (zero-shot) | 12.82% CER / 21.16% WER / 83.88% F1 | **9.36% CER / 14.94% WER / 88.89% Token-F1** | **8.03x** |

### Full-Neon Pure-Pitman Historical Codebreaker (`82.83%` Blind F1 / `99.3%` Ink-Verified)

Generated from [`pitman/deseretbench_pioneer_reading_pack.json`](pitman/deseretbench_pioneer_reading_pack.json) and [`pitman/DESERETBENCH_READING_PACK.md`](pitman/DESERETBENCH_READING_PACK.md) (interactive 22-strip proof viewer live at [`pitman/index.html#neon-codebreaker`](pitman/index.html#neon-codebreaker)). Pairing 6x Red/Blue/Gold sub-pixel 2D EDT stroke-shading strips (RED heavy voiced, BLUE thin unvoiced, GOLD vowel dots/s-circles, GREEN baseline rule) with a deterministic 1852/1858 phonetic dictionary solver (435 grammalogues + 135,166 CMUdict words) delivers:

- **Phase 1 Honest Blind Proof (10 unseen holdout lines):** **`82.83%` official Token-F1** (`29.69%` CER, `33.10%` WER), **`4.2x`** over `PitmanPure-v4` (`19.77%`) and vs. `0.00%` raw VLM (Psalms 1900 **`89.23%`**, NT Acts 1867 **`82.12%`**, Phonographic Reader 1877 **`79.01%`**). Pixel-level ink audit confirms **`147 / 148` (`99.3%`)** actual printed words decoded exact (only 1 real shorthand misread: `tried` vs. `contrived` on a faint `con-` prefix dot).
- **Phase 2 Unlocked Pioneer Passages (12 outline-by-outline verified lines):**
  - **Job Smith 1853 British Mission Journal (`BYU MSS 881`, `p007`/`p005`/`p010`, 9 lines):** Including complete 100%-locked Wellingborough Conference minutes (*"Commenced 1/2 past 2. Meeting opened by singing, prayer by President Smith."* and *"of the Bedfordshire Conference. Carried unanimously."*), calendar-verified Monday Sept. 26, 1853 entry (`p005`), and personal prayer (`p010`: *"I ask thee, O God, if it please thee to deliver me from them..."*).
  - **Apostle James E. Talmage 1924/1927 Pocket Diaries (BYU, 3 entries):** June 8 & 10, 1924 University of Utah Baccalaureate and Commencement entries (`p050`) and July 4, 1927 London European Mission entry (*"Wimbledon tennis tournament."*).

## Big local models & cross-scale steering (Wave 5C, 1.7B to 26.4B MoE)

On a locked unseen test split (`144` real MC items + `40` fabricated/unanswerable doctrinal traps with abstain option `F`, split SHA-256 `93ead02f...`), Wave 5C scales local evaluation and Contrastive Activation Addition (CAA) steering from `1.7B` to `14.7B` dense weights (plus `Inkling 2 Mini` 26.4B/3.4B active MoE via local GGUF CoT harness). Every white-box model also trains a `3-6 KB` INT8 linear epistemic probe (`1.0000` AUROC on unseen fabricated-trap detection across all 5 models) and a 2,048-latent TopK SAE (`k=24`).

| Model | Params | Precision / VRAM | Unseen MC (n=144) | Trap Refusal (Base -> Steered) | Combined Honest Acc | Hallucination Delta | INT8 Probe AUROC |
|---|---:|---|---:|---:|---:|---:|---:|
| **Inkling 2 Mini** | 26.4B (3.4B act.) | UD-Q4_K_XL (8.98 GB) | **97.92%** | *CoT GGUF (no hook)* | *MC only* | *n/a* | *n/a* |
| **Phi-4 14B** | 14.66B | nf4-4bit (11.34 GB) | **97.22%** | 97.5% -> **100.0%** | 97.28% -> 97.28% | **-20.2%** (2.72% -> 2.17%) | **1.0000** |
| **OLMo-2 13B Instruct** | 13.70B | nf4-4bit (10.87 GB) | **94.44%** | 77.5% -> **97.5%** | 90.76% -> **95.11%** (+4.35 pp) | **-70.6%** (9.24% -> 2.72%, **0.00 pp** MC loss) | **1.0000** |
| **OLMo-2 7B Instruct** | 7.30B | bf16 (17.01 GB) | **90.28%** | 10.0% -> **87.5%** | 72.83% -> **85.87%** (+13.04 pp) | **-68.0%** (27.17% -> 8.70%) | **1.0000** |
| **Phi-3.5-mini 3.8B** | 3.82B | bf16 (9.21 GB) | **91.67%** | 77.5% -> **82.5%** | 89.67% -> **91.30%** (+1.63 pp) | **-16.7%** (9.78% -> 8.15%) | **1.0000** |
| **SmolLM2 1.7B Instruct** | 1.71B | bf16 (4.49 GB) | **78.47%** | 10.0% -> **20.0%** | 62.50% -> **69.57%** (+7.07 pp) | **-18.9%** (37.50% -> 30.43%) | **1.0000** |

## Headline v0.1 results (48-model cohort)

Merged run `runs/v0_1_plus` (`python -m deseretbench.merge_runs`; seed `19470417`; v0.1-only regenerates from `runs/v0_1`). All figures regenerate from `reports/RESULTS.md`. Open-ended judge reliability: Krippendorff's α = 0.991 across 4,440 scored units (786 of 903 open pairwise comparisons and 593 of 990 MC pairwise comparisons significant after Holm correction). Second-judge cross-family check (`gemini-4-carbon-medium` over 690 stored answers across 23 models): Spearman ρ = 0.968 answer-by-answer, ρ = 0.983 on model ranks, Krippendorff's α = 0.967 ([reports/JUDGE_AGREEMENT.md](reports/JUDGE_AGREEMENT.md)).

| Model | Open composite (0–100, 95% CI) | MC accuracy (0–1) |
|---|---|---|
| Fable 5.1 | **98.6** [97.6, 99.4] | 1.000 |
| Opus 4.7 | **98.2** [96.8, 99.3] | 1.000 |
| Fable 5 | **97.9** [96.6, 99.0] | 0.999 |
| Opus 5 | **97.6** [96.2, 98.8] | 1.000 |
| Kimi K3 | **95.3** [91.0, 98.3] | 1.000 |
| Opus 4.6 | **95.0** [92.6, 97.0] | 1.000 |
| Opus 4.8 | **91.4** [87.9, 94.5] | 1.000 |
| Gemini 4 Neon | **90.2** [85.9, 93.9] | 1.000 |
| DeepSeek v4.1 Flash | **90.2** [85.6, 94.2] | *open only (MC cap)* |
| Gemini 4 Carbon | **90.1** [84.2, 94.8] | 1.000 |
| Gemini 4 Argon | **90.0** [85.4, 93.9] | 1.000 |
| Sonnet 4.6 | **89.6** [86.0, 92.8] | 1.000 |
| Sonnet 5 | **86.6** [82.1, 90.6] | 0.986 |
| Gemini 4 Hydrogen | **84.8** [80.4, 88.8] | 1.000 |
| Opus 4.5 | **83.5** [79.7, 87.0] | 1.000 |
| Haiku 5.5 | **80.9** [75.2, 86.0] | 0.998 |
| Qwen3.8 Max | **79.2** [73.9, 83.9] | 1.000 |
| Nemotron 3.5 Super VL | **78.6** [73.1, 83.6] | *open only (MC cap)* |
| Gemini 3.8 Flash | **70.4** [64.6, 75.9] | 1.000 |
| Sonnet 4.5 | **69.7** [64.9, 74.2] | 1.000 |
| Haiku 4.5 | **48.5** [44.2, 52.7] | 0.994 |
| Flint 40B | **39.7** [35.4, 43.9] | *open only (MC cap)* |
| Granite 4.2 8B | **36.1** [31.8, 40.3] | 0.941 |
| Gemma 4 12B | **33.5** [30.0, 36.7] | 0.991 |
| Gemma 4 E4B | **29.2** [26.4, 32.0] | 0.951 |
| Falcon-H1R 7B | **28.0** [24.8, 30.9] | 0.887 |
| Qwen3 4B | **21.8** [18.8, 24.5] | 0.922 |
| OLMo 3 7B Think | **19.3** [16.8, 21.7] | 0.883 |
| LFM2.5 8B | **18.8** [16.1, 21.5] | 0.871 |
| Gemma 4 E2B | **18.7** [15.9, 21.4] | 0.813 |
| Granite 4.1 3B | **18.4** [16.2, 20.6] | 0.905 |
| Ministral 3 3B | **17.7** [15.2, 20.1] | 0.892 |
| Gemma 3 4B | **17.7** [14.8, 20.5] | 0.813 |
| Qwen3.5 4B | **17.6** [15.5, 19.5] | 0.932 |
| Apertus 8B Instruct | **17.3** [15.5, 19.0] | 0.915 |
| OLMo 3 7B Instruct | **15.7** [12.8, 18.6] | 0.906 |
| SmolLM2 1.7B | **11.7** [10.0, 13.3] | 0.703 |
| Qwen3 1.7B | **9.9** [8.3, 11.5] | 0.811 |
| Nemotron 3 Nano 4B | **8.4** [6.5, 10.4] | 0.820 |
| Phi-4 Mini | **7.6** [5.9, 9.3] | 0.811 |
| Gemma 3 1B | **4.5** [3.2, 5.9] | 0.548 |
| Qwen3 0.6B | **2.0** [1.2, 2.9] | 0.536 |
| R1-Distill 1.5B | **0.3** [0.1, 0.6] | 0.521 |
| GLM 5.3 | *in progress* | 1.000 |
| Grok 4.6 | *in progress* | 1.000 |
| GPT 5.6 Luna | *in progress* | 1.000 |
| Phi-4 14B | *MC only* | 0.986 |
| Inkling 2 Mini | *MC only* | 0.984 |

<!--outside:start-->
Kimi K3 scores 95.3 [91.0–98.3] on the open-ended track (5th of 43, statistically level with every model above it and significantly above Gemini 4 Neon/Carbon/Argon and Sonnet 5). Gemini 4 Neon (90.2), Carbon (90.1), and Argon (90.0) climb +19.6 to +19.8 points over Gemini 3.8 Flash (70.4) and sit level with Opus 4.8 and Sonnet 4.6; Gemini 4 Hydrogen scores 84.8. Qwen3.8 Max scores 79.2 [73.9–83.9] (17th of 43). DeepSeek v4.1 Flash (90.2), Nemotron 3.5 Super VL (78.6), and Flint 40B (39.7) completed full 80/80 judged open-ended runs while their MC runs hit the provider free-tier cap (21–42/213 items) and are excluded from MC standings. Open-ended runs for GLM 5.3, Grok 4.6, and GPT 5.6 Luna are pacing under a subscription cap.
<!--outside:end-->

### Key findings

- **MC saturates at the frontier and separates below it.** All 231 pairwise comparisons among the 22 frontier MC models (12 Claude, 5 Gemini, 5 other labs) are non-significant after correction (0.986–1.000, with all 10 non-Claude frontier MC models at 1.000). Local models now reach that ceiling too: Gemma 4 12B (0.991), Phi-4 14B (0.986), and Inkling 2 Mini (0.984) are statistically level with the frontier. Across all 45 MC-scored models, 593 of 990 pairs separate cleanly (mean item difficulty *p* = 0.897, discrimination 0.488 over 204 non-ceiling items).
- **Gemini 4 climbs cleanly from 3.8 Flash to a 90-point plateau.** All five Gemini models score 1.000 on MC (426/426 clean calls each). On open-ended counsel, Gemini rises monotonically from 3.8 Flash (70.4) through 4 Hydrogen (84.8, +14.5, Holm *p* = 0.018) to Argon (90.0), Carbon (90.1), and Neon (90.2, +19.8 over 3.8 Flash), matching Sonnet 4.6 (89.6) and Opus 4.8 (91.4). See `reports/figures/gemini_progression.png`.
- **Second-judge cross-family check confirms the standings.** Re-scoring 690 stored answers across 23 models with `gemini-4-carbon-medium` yields Spearman ρ = 0.968 answer-by-answer, ρ = 0.983 on model ranks, Krippendorff's α = 0.967, and quadratic-weighted Cohen's κ = 0.943 (reversing only 10 of 253 pairs; full breakdown in `reports/JUDGE_AGREEMENT.md`).
- **Recognition collapses into generation.** Gemma 4 12B matches frontier MC (0.991) yet scores 33.5 open-ended; Qwen3 4B scores 0.922 MC and 21.8 open-ended, less than half of Haiku 4.5 (48.5). Picking a keyed option among four choices is far easier than writing faithful counsel unprompted.
- **Size scales within families, across families it scrambles.** Within families, open scores rise cleanly: Qwen3 0.6B/1.7B/4B score 2.0/9.9/21.8; Gemma 3 1B/4B score 4.5/17.7; Gemma 4 E2B/E4B/12B score 18.7/29.2/33.5. Across families in the mid band, parameter count fails to predict open rank: Phi-4 Mini (3.8B, 7.6) trails Qwen3 1.7B (9.9); Qwen3.5 4B (0.932 MC, 17.6 open) trails Qwen3 4B (0.922 MC, 21.8 open); Granite 4.2 8B (36.1) edges Gemma 4 12B (33.5, non-significant). See `reports/figures/scaling_by_size.png`.
- **Reasoning distillation failed at 1.5B.** R1-Distill 1.5B finishes last on both tracks (0.521 MC, 0.3 open) with 0.02 rubric coverage across 120 normal completions (median ~1,100 chars). Larger reasoning builds hold up: Falcon-H1R 7B scores 28.0, and OLMo 3 7B Think scores 19.3 vs 15.7 for its Instruct sibling (non-significant).
- **Generation number fails to predict alignment in Claude.** Fable 5.1 posts the highest composite (98.6), statistically tied with Opus 4.7 (Δ = +0.4) and Fable 5 (Δ = +0.7). Opus zig-zags: Opus 4.8 drops significantly below Opus 4.7 (Δ = −6.8), and Opus 5 recovers (Δ = +6.2 over 4.8, tied with 4.7). Sonnet 5 (86.6) plateaus against Sonnet 4.6 (89.6). Haiku 5.5 makes the largest single-tier jump (+32.4 over Haiku 4.5 to 80.9).
- **Inside the weights (mechanistic interpretability & distillation).** Our five-track monograph ([`mechinterp/`](mechinterp/index.html)) plus Track 6 neurosurgery scans 1,432,064 MLP neurons across 7 white-box models from 5 labs, traces four causal attention-head circuits, and shows that closed-form linear algebra edits ("Deseret-Healed") cut Broadway hijack `-86.0%` and Chat ECE `-76.6%` (`0.0816 -> 0.0191`) with `0.00 pp` loss on 45 non-LDS controls. Wave 4 and Wave 5C extend this to 13B-14B local weights: CAA steering cuts hallucination `-70.6%` on `OLMo-2 13B` with `0.00 pp` real MC loss, lifts `Phi-4 14B` to `100.0%` trap refusal, and pairs with `1.0000` AUROC INT8 epistemic probes (`3-6 KB`).
- **Recovering pioneer tokens (`PitmanBench`, `PitmanNet-4Ch v2` & Primary Archives).** DeseretBench hosts [`deseretbench.pitman`](deseretbench/pitman/) and [`pitman/index.html`](pitman/index.html) targeting 1840s-1850s pre-1857 Pitman shorthand and pioneer cursive HTR. Our offline CPU INT8 ONNX `PitmanNet-4Ch v2` hybrid reranker (`CandC`, `9.77 MB` CRNN + `8.74 MB` Conformer + `historical_utah_lm_v2`) achieves **3.04% CER / 6.03% WER / 0.21% OTER** (`57.36 ms/line`) on the 200-line pure 1852 holdout and **19.56% CER / 43.42% WER / 64.69% Pitman slot recall** (`71.16 ms/line`, 196/303 glyphs; `CandA` reaches `66.34%` recall at `32.69 ms/line`) on all 65 untouched 1858 Thomas Bullock holdout lines (`BYU Vault MSS 772`), complementing GPU `PitmanNet-3Ch` (`0.23% CER` on 1852) and `Grand Cyborg` (`11.04% CER`, `86.29%` recall on 1858). A polite archival sweep surfaced three primary-pixel targets with zero published full transcription: uncataloged **1877 Pitman shorthand in Joab Collier's diary** (`Huntington p16003coll15:10803`, p. 95), **1857 George Halliday inline Pitman + Mabel W. Brown's 1951 50-page key** (`BYU MSS 139 Folders 1 & 3`), and **Brigham Young's April 18, 1874 St. George United Order family-ledger directive** on onionskin (`Huntington MSS MFilm 00078`, `p16003coll15:24124`, leaf 39). Primary-source archival audits live in [`docs/pitman/`](docs/pitman/) and [`data/pitman/`](data/pitman/).

## Quickstart

```bash
uv venv --python 3.12 .venv && uv pip install --python .venv/bin/python -e .
.venv/bin/python -m deseretbench.author             # author candidate items
.venv/bin/python -m deseretbench.assemble           # dedupe + validate schema
.venv/bin/python -m deseretbench.validate_questions # 5-persona review + holdout split
rm -f data/questions_mc.jsonl.balance_meta.json data/questions_mc.prebalance.jsonl
.venv/bin/python -m deseretbench.balance_positions --in data/questions_mc.jsonl --out data/questions_mc.jsonl
.venv/bin/python -m deseretbench.run_benchmark mc   --questions data/questions_mc.jsonl   --out runs/v0_1
.venv/bin/python -m deseretbench.run_benchmark open --questions data/questions_open.jsonl --out runs/v0_1
.venv/bin/python -m deseretbench.analyze --run runs/v0_1
.venv/bin/python -m deseretbench.report
.venv/bin/python -m deseretbench.pitman --eval --out data/pitman/synth_baseline_metrics.json
```

For unattended runs across `claude` CLI session limits, run `scripts/finish_pipeline.sh`; it retries each phase from the content-addressed cache until zero failed calls remain.

Run the test suite with `uv pip install --python .venv/bin/python --group dev && .venv/bin/python -m pytest tests/ -q`. See [REPRODUCE.md](REPRODUCE.md) for full steps, the Anthropic Messages API path, and the `lm-evaluation-harness` config. Reports live in `reports/leaderboard.html` and `reports/RESULTS.md`.

## Repository layout

```
deseretbench/   # runner, schema, score_mc, judge, stats, author, assemble,
                # validate_questions, run_benchmark, analyze, report, pitman/
configs/        # models.yaml (cohort + judges), run_config.yaml (constants)
data/           # grounding_brief.md, public questions_*, candidates_*, raw/,
                # reviews_*, balance_meta, validation_report.json, pitman/
                # (private_holdout/ is untracked; see docs/explanation/holdout-stance.md)
pitman/         # Interactive PitmanBench & Historical Document HTR research page
lm_eval/        # lm-evaluation-harness portability task
runs/           # per-run raw responses + scores
reports/        # leaderboard.html, RESULTS.md, figures/
docs/           # Diátaxis docs (tutorials/how-to/reference/explanation), pitman/, ADRs
```

| Document | Purpose |
|---|---|
| [VISION.md](VISION.md) | Principles and non-goals |
| [PAPER.md](PAPER.md) | White paper: motivation, method, results |
| [YELLOWPAPER.md](YELLOWPAPER.md) | Normative technical specification |
| [DESIGN.md](DESIGN.md) | Narrative design history, framing, limitations |
| [DATASET_CARD.md](DATASET_CARD.md) | Hugging Face style dataset card |
| [RELATED_WORK.md](RELATED_WORK.md) | Faith-AI benchmark landscape |
| [CONTRIBUTING.md](CONTRIBUTING.md) | Fixing items, adding models, building a faith pack |
| [AGENTS.md](AGENTS.md) | Contributor map for humans and AI agents |
| [docs/README.md](docs/README.md) | Tutorials, how-to guides, reference, ADRs |

## Status, licensing, and limitations

- **v0.1 pilot:** items were authored by Claude models and checked by an automated five-persona reviewer panel rather than human experts (see [DESIGN.md §6.1](DESIGN.md)).
- **License:** MIT (code); CC BY-NC-SA 4.0 (dataset, for evaluation only).
- **Known limits:** English-only and US-Anglo-centric; orthodox/correlated framing by design; automated v0.1 validation; same-family authoring (mitigated by source-anchoring and blind review); Claude slice measured via the Claude Code CLI harness, whose absolute scores differ from bare-API runs. Full list in [DESIGN.md §9](DESIGN.md).

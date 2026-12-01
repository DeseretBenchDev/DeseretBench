# DeseretBench

More than a benchmark: DeseretBench is an open evaluation and mechanistic interpretability effort dedicated to ensuring the restored gospel of Jesus Christ and the Latter-day Saint people are faithfully, accurately, and richly represented in large language models, so members and seekers alike can gather Zion effectively and live fuller lives. 48 models (45 MC, 43 open-ended), 19 vendors, 213 multiple-choice items, 40 open-ended scenarios, judge Krippendorff's α = 0.991 (cross-checked against a second judge family, Spearman ρ = 0.983 across 23 models).

Live site: [deseretbenchdev.github.io/DeseretBench/](https://deseretbenchdev.github.io/DeseretBench/) · Mechanistic interpretability monograph: [Inside the Default Library](mechinterp/index.html) ([raw neuron browser](mechinterp/neurons.html)) · **Second research pillar:** [PitmanBench & Historical Document HTR](pitman/index.html) · [Question explorer](reports/explorer.html).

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

## Headline results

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
- **Inside the weights (mechanistic interpretability).** A companion five-track study ([`mechinterp/`](mechinterp/index.html)) scans 698,368 SwiGLU MLP neurons across Qwen2.5-1.5B (Base & Instruct) and SmolLM2-1.7B-Instruct, trains five 6,144-latent TopK SAEs, traces four causal attention-head circuits, and shows that patching the official Church name into *"Mormons"* at Layer 26 boosts `friendly` +2.995 nats (20.0×) while cutting `cult` −2.359 nats (−10.6×).
- **PitmanBench & Historical Document HTR (second research pillar).** DeseretBench now hosts [`deseretbench.pitman`](deseretbench/pitman/) and an interactive research showcase ([`pitman/index.html`](pitman/index.html)) targeting 1840s-1850s pre-1857 Pitman shorthand (George D. Watt era) and 19th-century pioneer cursive HTR. On `PitmanBench-Synth` (`data/pitman/synth_baseline_metrics.json`), our exact $O(HW)$ 2D Euclidean Distance Transform 3-channel feature extractor achieves **99.47% light-vs-heavy stroke accuracy** (`ROC-AUC = 0.9998`, Fisher ratio `57.444`), **0.61 px** automatic baseline MAE, and **97.06%** 3-position baseline accuracy across 190 strokes and 102 outlines. Primary-source archival audits live in [`docs/pitman/`](docs/pitman/) and [`data/pitman/`](data/pitman/).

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

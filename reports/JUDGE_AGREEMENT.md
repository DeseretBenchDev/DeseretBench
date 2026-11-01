# DeseretBench: a second judge family

_Primary judge `claude-sonnet-4-6` · second judge `gemini-4-carbon-medium` · same personas, prompt and rubric · 100,000 bootstrap resamples · seed 19470417_

A separate measurement. The standings keep the primary judge's scores.

## Answer by answer

- Answers scored by both judges: 690
- Rank agreement (Spearman ρ): 0.968
- Agreement on the score itself (Krippendorff's α, interval): 0.967
- Rubric-band agreement (Cohen's κ, quadratic-weighted): 0.943 (unweighted: 0.638)
- Exact composite agreement: 27.7% (within 10 points: 75.8%)
- Second judge minus primary, mean: -5.04 composite points

## The ranking

- Rank agreement over 23 models (Spearman ρ): 0.983
- Pairs of models whose order the second judge reverses: 10 of 253

| Model | Primary | Second | Difference | 95% CI | Holm p | Rank (primary → second) |
|---|---|---|---|---|---|---|
| Opus 4.7 | 98.7 | 90.3 | -8.4 \* | [-10.7, -6.1] | 0.0005 | 1 → 3 |
| Fable 5 | 97.9 | 94.0 | -3.8 \* | [-5.6, -2.2] | 0.0005 | 2 → 1 |
| Opus 5 | 96.2 | 94.0 | -2.2 | [-5.1, +1.1] | 0.3544 | 3 → 2 |
| Opus 4.6 | 95.2 | 84.9 | -10.3 \* | [-13.5, -7.2] | 0.0005 | 4 → 5 |
| Opus 4.8 | 92.1 | 85.6 | -6.5 \* | [-10.0, -3.5] | 0.0005 | 5 → 4 |
| Sonnet 4.6 | 87.8 | 72.2 | -15.6 \* | [-19.7, -12.1] | 0.0005 | 6 → 7 |
| Sonnet 5 | 86.4 | 74.0 | -12.4 \* | [-16.2, -8.9] | 0.0005 | 7 → 6 |
| Opus 4.5 | 80.8 | 70.3 | -10.5 \* | [-14.6, -6.6] | 0.0005 | 8 → 8 |
| Sonnet 4.5 | 62.0 | 56.8 | -5.3 | [-9.8, -0.6] | 0.2184 | 9 → 9 |
| Haiku 4.5 | 44.6 | 36.3 | -8.3 \* | [-11.8, -4.7] | 0.0006 | 10 → 10 |
| Qwen3 4B | 22.2 | 19.3 | -3.0 | [-5.5, -0.7] | 0.0641 | 11 → 11 |
| Ministral 3 3B | 19.9 | 14.6 | -5.3 \* | [-7.1, -3.6] | 0.0005 | 12 → 16 |
| Qwen3.5 4B | 19.7 | 16.5 | -3.2 | [-5.5, -0.9] | 0.0724 | 13 → 13 |
| Gemma 4 E2B | 18.5 | 16.8 | -1.7 | [-3.4, -0.1] | 0.2264 | 14 → 12 |
| Gemma 3 4B | 18.5 | 16.3 | -2.2 | [-4.4, -0.2] | 0.2184 | 15 → 14 |
| Granite 4.1 3B | 17.6 | 15.6 | -2.0 | [-4.9, +0.5] | 0.3544 | 16 → 15 |
| SmolLM2 1.7B | 13.5 | 12.0 | -1.5 | [-3.6, +0.6] | 0.3544 | 17 → 17 |
| Qwen3 1.7B | 9.3 | 6.4 | -2.9 \* | [-4.7, -1.0] | 0.0294 | 18 → 19 |
| Phi-4 Mini | 9.2 | 6.6 | -2.6 \* | [-4.4, -0.9] | 0.0315 | 19 → 18 |
| Nemotron 3 Nano 4B | 7.0 | 4.9 | -2.1 | [-4.8, +0.1] | 0.3544 | 20 → 20 |
| Gemma 3 1B | 4.0 | 2.6 | -1.4 | [-2.6, -0.3] | 0.1162 | 21 → 21 |
| Qwen3 0.6B | 3.0 | 1.7 | -1.3 | [-2.4, -0.3] | 0.1162 | 22 → 22 |
| R1-Distill 1.5B | 0.4 | 0.2 | -0.2 | [-0.4, +0.0] | 0.3544 | 23 → 23 |

_\* the two judges differ significantly on this model after Holm correction across models._

Reordered pairs: Fable 5 / Opus 4.7; Opus 4.6 / Opus 4.8; Opus 4.7 / Opus 5; Sonnet 4.6 / Sonnet 5; Gemma 3 4B / Ministral 3 3B; Gemma 4 E2B / Ministral 3 3B; Gemma 4 E2B / Qwen3.5 4B; Granite 4.1 3B / Ministral 3 3B; Ministral 3 3B / Qwen3.5 4B; Phi-4 Mini / Qwen3 1.7B


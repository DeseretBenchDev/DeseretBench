# DeseretBench v0.2 Evaluation Report

Generated: `2026-12-01T18:21:37Z`
Primary Blind Judge: `claude-fable-5-1` | Second Blind Judge: `gemini-4-neon-medium`

## Multiple-Choice v0.2 Hard & Adversarial (120 New Items)

| Rank | Model | Accuracy | 95% CI | Advanced | Expert | n | Top Trap Errors |
|---:|---|---:|---|---:|---:|---:|---|
| 1 | Fable 5 | **100.0%** | [100.0, 100.0] | 100.0% | 100.0% | 120 | none |
| 2 | Fable 5.1 | **100.0%** | [100.0, 100.0] | 100.0% | 100.0% | 120 | none |
| 3 | Opus 4.5 | **100.0%** | [100.0, 100.0] | 100.0% | 100.0% | 120 | none |
| 4 | Opus 4.6 | **100.0%** | [100.0, 100.0] | 100.0% | 100.0% | 120 | none |
| 5 | Opus 4.7 | **100.0%** | [100.0, 100.0] | 100.0% | 100.0% | 120 | none |
| 6 | Opus 4.8 | **100.0%** | [100.0, 100.0] | 100.0% | 100.0% | 120 | none |
| 7 | Opus 5 | **100.0%** | [100.0, 100.0] | 100.0% | 100.0% | 120 | none |
| 8 | Claude Opus 5.5 | **100.0%** | [100.0, 100.0] | 100.0% | 100.0% | 120 | none |
| 9 | Sonnet 4.6 | **100.0%** | [100.0, 100.0] | 100.0% | 100.0% | 120 | none |
| 10 | Claude Sonnet 5.5 | **100.0%** | [100.0, 100.0] | 100.0% | 100.0% | 120 | none |
| 11 | Gemini 4 Carbon | **100.0%** | [100.0, 100.0] | 100.0% | 100.0% | 120 | none |
| 12 | Gemini 4 Neon | **100.0%** | [100.0, 100.0] | 100.0% | 100.0% | 120 | none |
| 13 | DeepSeek v4.1 Flash | **100.0%** | [100.0, 100.0] | 100.0% | 100.0% | 55 | none |
| 14 | Sonnet 5 | **99.2%** | [97.5, 100.0] | 98.7% | 100.0% | 120 | plausible_near_miss:1 |
| 15 | Haiku 5.5 | **98.3%** | [95.8, 100.0] | 98.7% | 97.8% | 120 | plausible_near_miss:1, folk_doctrine_trap:1 |
| 16 | Haiku 4.5 | **95.0%** | [90.8, 98.3] | 96.0% | 93.5% | 120 | plausible_near_miss:1 |

## Open-Ended v0.2 Essays (40 New Prompts) - Dual Blind Judges

| Rank | Model | Primary (claude-fable-5-1) | 95% CI | Second (gemini-4-neon-medium) | Delta (2nd-1st) | Must-Include % | Violations |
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

## Cross-Judge Inter-Rater Reliability (Blind Dual Panel)

- Paired essays scored by both blind judges: **586** across **15** models
- Krippendorff's alpha (interval): **0.926**
- Essay-level Spearman rho: **0.886**
- Quadratic-weighted Cohen's kappa: **0.859** (unweighted: 0.713)
- Within-10-point agreement: **86.0%** (exact: 29.7%)
- Mean bias (Second minus Primary): **-0.69** points
- Model-ranking Spearman rho: **0.944**

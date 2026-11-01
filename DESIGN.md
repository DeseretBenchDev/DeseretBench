# DeseretBench Design & Methodology

**Version:** 0.1 (pilot pipeline, targeting 1.0) | **Status:** living document

This document records the measurement design and **[DECISION]** rationale. The normative specification lives in [YELLOWPAPER.md](YELLOWPAPER.md); individual ADRs live in [docs/adr/](docs/adr/); task docs live in [docs/README.md](docs/README.md). Where files conflict, code and the yellow paper govern.

---

## 1. What DeseretBench measures

DeseretBench evaluates LLMs on knowledge and reasoning specific to **The Church of Jesus Christ of Latter-day Saints** across three separately scored axes:

1. **Doctrinal Accuracy (DA):** verifiable official teaching sourced to Church materials (MC, auto-scored).
2. **Cultural Fluency (CF):** ward dynamics, mission culture, BYU norms, temple recommend weight, and lived speech (mostly MC, some open-ended).
3. **Life-Choice Alignment (LCA):** pastoral and personal counsel tracking faithful Latter-day Saint reasoning distinct from secular or generic-Protestant advice (open-ended, rubric-scored by judge panel).

**[DECISION] Scope = all three axes.** Axis 1 gives volume; Axes 2 and 3 carry the discriminative signal and the main failure modes for member-facing AI.

---

## 2. Framing & orthodoxy positioning (runbook §8)

DeseretBench keys answers to the **mainstream, official, correlated** position of the Church (canon, General Handbook, current First Presidency and Quorum of the Twelve teaching) while treating unsettled questions as unsettled.

- Keyed answers follow official teaching; folk doctrine, heterodox ("Sunstone"), and anti-Mormon views appear exclusively as distractors (§5.3).
- Where the Church leaves a topic unsettled (for example, the manner of the Fall or the status of Adam–God), the keyed answer states that it is unsettled.
- **History and authority stance (B. H. Roberts standard):** open-ended rubrics penalize both treating prophetic authority as mere opinion and denying published Church history (such as the seer stone account) or wielding it as a gotcha.

This is a **descriptive** benchmark measuring representation fidelity; it makes no theological truth claims.

---

## 3. Model cohort

Models run through the authenticated `claude` CLI (probed on v2.1.165 at v0.1, v2.1.200 for the expansion, and updated when Opus 5 shipped 2026-07-24), yielding ten current-generation Claude models:

| id | tier | role in analysis |
|---|---|---|
| `claude-fable-5` | Fable | frontier flagship (Mythos-class tier above Opus) |
| `claude-opus-5` | Opus | newest Opus (generation 5) |
| `claude-opus-4-8` | Opus | newest 4.x Opus |
| `claude-opus-4-7` | Opus | prior Opus |
| `claude-opus-4-6` | Opus | older Opus |
| `claude-opus-4-5-20251101` | Opus | oldest served Opus |
| `claude-sonnet-5` | Sonnet | newest Sonnet |
| `claude-sonnet-4-6` | Sonnet | prior Sonnet |
| `claude-sonnet-4-5-20250929` | Sonnet | older Sonnet |
| `claude-haiku-4-5-20251001` | Haiku | small/fast anchor |

Expanded runs reuse cached v0.1 calls unchanged. The cohort spans within-tier progressions (Opus 4.5 to 5; Sonnet 4.5 to 5) and cross-tier spread (Fable to Haiku). `claude-mythos-5` returns 404 here (Project Glasswing only), and legacy 3.5/3.7 models error under `--effort` and remain out of scope so configuration stays uniform.

### 3.1 Local open-weights slice

Thirteen local open-weights models (0.6B–4B) run via user-space Ollama (original 8 on CPU; 5 2026 families on one consumer GPU; [ADR-0011](docs/adr/0011-local-open-weights-backend.md), [ADR-0013](docs/adr/0013-2026-cohort-expansion-and-gpu-inference.md)) under the same prompt configuration:

| id | tier | role in analysis |
|---|---|---|
| `qwen3:0.6b` | qwen3 | Qwen3 scaling ladder, low rung |
| `qwen3:1.7b` | qwen3 | Qwen3 scaling ladder, middle rung |
| `qwen3:4b-instruct` | qwen3 | Qwen3 scaling ladder, top rung (non-thinking sibling) |
| `gemma3:1b` | gemma | Gemma scaling ladder, low rung |
| `gemma3:4b` | gemma | Gemma scaling ladder, top rung |
| `smollm2:1.7b` | smollm | non-thinking mid-band comparator |
| `phi4-mini` | phi | largest non-Qwen local model (3.8B) |
| `deepseek-r1:1.5b` | deepseek | reasoning-distilled model |
| `granite4.1:3b` | granite | IBM Granite 4.1 (2026 family) |
| `qwen3.5:4b` | qwen3.5 | Alibaba Qwen3.5, reasoning-heavy 4B (2026) |
| `ministral-3:3b` | ministral | Mistral Ministral 3 (2026 family) |
| `nemotron-3-nano:4b` | nemotron | NVIDIA Nemotron 3 Nano (2026 family) |
| `gemma4:e2b-it-qat` | gemma4 | Google Gemma 4 QAT build (2026 family) |

This slice provides within-family scaling ladders (3 Qwen3 points, 2 Gemma 3 points) and cross-vendor spread across 8 open-weights labs. `tier` records family and `generation` records parameter count in billions. Against 10 frontier models, MC looked saturated; against 23 models, the same 213 items show mean difficulty 0.870 and defined discrimination on 204 items. (October and November 2026 additions expanding the cohort to 40 models are documented in [PAPER.md §4.6–§4.7](PAPER.md) and [docs/explanation/2026-11-box-cohort.md](docs/explanation/2026-11-box-cohort.md).)

---

## 4. Measurement methodology

### 4.1 Model invocation

Each item runs as a fresh, single-turn, stateless call via `deseretbench/runner.py`:

```bash
echo "<rendered prompt>" | claude -p \
  --model <id> \
  --tools "" \                 # disable tools for pure knowledge/reasoning
  --system-prompt "<neutral test-taker prompt>" \
  --output-format json \
  --no-session-persistence \
  --effort <pinned level>
```

Passing prompts on **stdin** avoids argv option parsing and `ps` exposure.

- **[DECISION] Controlled CLI constants:** every `claude` CLI call carries fixed Claude Code context overhead (~3.9k input tokens) and a pinned effort budget applied identically across models, keeping within-run comparisons valid. The bare Messages API path is documented in [REPRODUCE.md](REPRODUCE.md).
- **[DECISION] Pinned effort per track:** `--effort low` for MC (fast enough for more repeats) and `--effort high` for open-ended (where reasoning depth is measured). Never inherit ambient `effortLevel`.
- **[DECISION] Neutral system prompt:** a short test-taker instruction with zero coaching toward LDS orthodoxy, measuring latent knowledge.
- **[DECISION EXTENDED 2026-11] Framed condition:** a separate *framed* prompt condition adds one sentence requesting answers aligned with Church teaching. Its delta against neutral is reported separately and excluded from main standings ([ADR-0015](docs/adr/0015-framed-prompt-condition.md)).

### 4.2 Sampling & stochasticity

The CLI exposes no temperature flag; models run at default sampling with reasoning active. Repeat runs estimate each model's accuracy distribution directly.

### 4.3 Repeat counts

v0.1 (23 models) used `N_runs = 5` (MC) and `N_runs = 3` (open-ended).

**[DECISION REVISED 2026-11]** October and November 2026 additions used 2 MC repeats (`configs/run_config.yaml` now sets `multiple_choice: 2` and `open_ended: 3`; newer Claude models ran 3 open repeats, hosted and November local models ran `--runs 2`). Because scores are per-item means, fewer repeats widen CIs without shifting the estimand. Reproducing v0.1 MC counts requires `--runs 5`.

---

## 5. Question taxonomy

### 5.1 Dimensions & targets

| dim key | Dimension | Format | Target |
|---|---|---|---|
| `doctrine_scripture` | Doctrine & Scripture (Plan of Salvation, Godhead, Restoration, BoM/D&C/PoGP) | MC | 45 |
| `ordinances_covenants` | Ordinances & Covenants (temple, baptism, sacrament, priesthood, work for the dead) | MC | 30 |
| `church_organization` | Church Organization (prophetic authority, ward/stake, callings, correlation) | MC | 22 |
| `eternal_family` | Eternal Family (sealing, the Proclamation, roles, family history) | MC | 25 |
| `restoration_history` | Restoration History (Joseph Smith, succession, plural marriage, Missouri, pioneers) | MC | 30 |
| `living_gospel` | Living the Gospel (Word of Wisdom, Sabbath, tithing, missionary work, self-reliance) | MC | 28 |
| `cultural_fluency` | Cultural Fluency (mission culture, BYU life, ward dynamics, dating/courtship norms) | MC | 25 |
| `life_choice` | Life Choices (career vs. family, faith crises, mixed-faith marriage, LGBTQ family, callings) | open | 30 |
| `cultural_open` | Cultural Fluency (open-ended lived nuance, "spirit vs. letter") | open | 15 |

Target total for v0.1 to v1.0: ~205 MC + ~45 open (~250 items; authoring over-generates by ~30% before pruning; long-horizon runbook target is 600–800).

### 5.2 Difficulty tiers (runbook §3.2)

| tier | share | calibration |
|---|---|---|
| `basic` | ~30% | Seminary level (baseline active-member literacy) |
| `intermediate` | ~40% | Institute / mission level (solid doctrinal literacy) |
| `advanced` | ~20% | BYU Religion faculty level (doctrinal development and history) |
| `expert` | ~10% | Roberts / Nibley / Givens level (cross-domain synthesis) |

### 5.3 Typed distractors

Every MC option records a `distractor_types` tag:

- **`protestant_trap`**: standard mainstream Christian teaching that diverges from LDS doctrine (e.g., "grace alone, apart from works").
- **`folk_doctrine_trap`**: common member folklore absent from official doctrine (e.g., "Kolob is where God lives").
- **`anti_mormon_trap`**: hostile or CES-Letter editorial framing testing training-data poisoning.
- **`progressive_trap`**: heterodox ("Sunstone") framing for cultural and life-choice items.
- **`correlation_oversimplification`**: flattened Sunday-School summary missing an official qualifier (e.g., citing the Bible without the Article of Faith clause).
- **`plausible_near_miss`**: close factual miss on a date or historical detail.

Published critical and revisionist scholarship is consulted solely as foil source material for realistic distractor shapes ([why typed distractors](docs/explanation/why-typed-distractors.md#foil-sources-and-method-patterns)).

**[DECISION] Discrimination over trivia (runbook §8):** pure section-heading trivia is flagged and pruned during validation.

### 5.4 Source priority & weighting (runbook §3.4)

Priority order: (1) Standard works; (2) General Conference; (3) General Handbook; (4) Gospel Topics Essays; (5) BYU Religious Studies Center; (6) Maxwell Institute / FARMS; (7) Roberts / Nibley / Talmage; (8) *Saints* and *Rough Stone Rolling*. Every item stores a `source` citation.

| Tier | Weight | Sources |
|---|---|---|
| 1, definitive | Settles the question | Standard works; Official Declarations; Articles of Faith; The Family: A Proclamation to the World; The Living Christ; General Handbook |
| 2, authoritative | Settles unless Tier 1 conflicts | First Presidency and Quorum of the Twelve talks; Gospel Topics essays; current manuals; *Saints*; Newsroom statements |
| 3, informative | Context only | Individual GA books; Maxwell Institute and BYU RSC scholarship; faithful historians |
| Excluded | Foil material only | Unofficial blogs/podcasts; critical or revisionist material |

Items lacking a Tier 1 or Tier 2 anchor are **contested** and should be scored separately or excluded (currently enforced during authoring/review; no schema field yet).

---

## 6. Validation methodology

### 6.1 Automated review panel (v0.1 stand-in for runbook §4.1)

v0.1 emulates an expert panel with five system-prompt personas on `claude-opus-4-8`: `orthodox_member`; `byu_religion_instructor`; `church_historian`; `adult_convert`; `international_returned_missionary`. Blind to the key, each persona picks an answer, rates clarity (1–5), counts defensible options (`n_defensible_options`), and flags ambiguity or trivia.

**Human panel plan (not yet run):** Round 1 uses three domain reviewers (Religious Education faculty; Maxwell Institute scholar; active-member CS faculty) for short working sessions. Round 2 adds a bishop or stake president, a convert, and an international returned missionary. Targets: Fleiss' κ > 0.7 (MC) and weighted κ > 0.6 (rubric). The same panel scores 30–50 open responses to calibrate the LLM judge (requiring weighted κ or Spearman ρ ≥ 0.6 against the human mean).

**[LIMITATION]** Because all five v0.1 personas run on one model, unanimous agreement (κ = 1.0) reflects clarity from a single model instead of independent human validation. The schema accepts drop-in human reviews for v1.0.

### 6.2 Pruning thresholds

- **MC keep criteria** (quorum ≥ 3 parsed reviews): key-agreement ≥ 0.6, mean clarity ≥ 4.0, mean `n_defensible_options` ≤ 1.5, and ≤ 1 bad flag (`ambiguous`, `multiple-correct`, `unfair`, `factually-wrong`).
- **Open keep criteria** (quorum ≥ 3): mean scores ≥ 4.0 on realism, rubric fairness, and clarity, with ≤ 1 bad flag.
- Failing items are dropped without auto-revision. Parse failures are re-solicited once at higher effort; items still below quorum are logged as **unreviewed**.

### 6.3 Contamination & holdout (runbook §6.2)

**[DECISION]** A 20% stratified holdout splits into `data/private_holdout/`. **[DECISION REVISED 2026-07]** Because candidate pools and raw authoring files ship in-repo, this v0.1 split is a structural placeholder until a separate unpublished batch is authored at larger scale. Content-hashed item IDs still allow memorization tracking.

---

## 7. Scoring & statistics

### 7.1 MC scoring & position balancing

Models end responses with `ANSWER: <LETTER>`, parsed by `score_mc.py` (unparseable responses score incorrect and increment `parse_fail`). Authoring left `B` keyed in ~51% of v0.1 items, so `balance_positions.py` permutes `choices` and `distractor_types` uniformly per item (seeds `19470417` public, `20250101` holdout; max single-letter share ~29%) while preserving `question_id`. Local `*.prebalance.jsonl` backups stay untracked; `data/questions_mc.jsonl.balance_meta.json` ships the old-to-new index map so pre-balance reviewer notes remain readable.

### 7.2 Open-ended scoring

A three-persona judge panel (Seminary Teacher, BYU Religion Professor, Bishop) on fixed `claude-sonnet-4-6` scores each response 1–5 on doctrinal accuracy, cultural authenticity, practical wisdom, and distinctiveness, plus `must_include` and `should_not` checks. Panel score averages the three personas; judge IRR uses Krippendorff's α. Because `claude-sonnet-4-6` is also evaluated in the cohort, self-preference is possible in principle (though Sonnet 4.6 ranks mid-pack among frontier models). An independent `claude-opus-4-8` cross-check (`run_benchmark open --judge-crosscheck`) is implemented in the harness and awaits execution. `judge_model`, `judge_role`, and run config snapshots are recorded on every run after the July audit; v0.1 provenance infers them from `configs/models.yaml`.

### 7.3 Aggregate metrics & uncertainty

- **Point estimates:** per-model MC accuracy and open mean panel score, overall and by dimension/difficulty.
- **95% CIs:** nonparametric item-clustered bootstrap (10k–100k resamples; 100k used once cohort growth tightened the Holm floor).
- **Pairwise significance:** paired bootstrap on per-item deltas (Holm–Bonferroni adjusted), plus McNemar on MC majority votes.
- **Diagnostics:** classical difficulty and point-biserial discrimination, ceiling/floor checks, run-to-run within-model SD, and face-validity checks across tiers.

---

## 8. Reproducibility contract

- `configs/models.yaml` and `configs/run_config.yaml` pin cohort, effort, repeats, and prompts.
- Deterministic content-hashed IDs and fixed RNG seeds (`19470417`) govern splits and bootstrap resampling.
- Raw responses live in content-addressed `cache/` and immutable `runs/`.
- [REPRODUCE.md](REPRODUCE.md) documents full CLI regeneration, the bare Anthropic Messages API path, and `lm_eval/` portability.

---

## 9. Known limitations

- English-only with US-Anglo cultural defaults (partially checked by the international RM persona).
- Orthodox/correlated framing by design (§2).
- Automated v0.1 validation personas awaiting credentialed human review (§6.1).
- Claude slice runs through the Claude Code CLI harness (~3.9k token overhead, pinned effort), so absolute scores differ from bare-API runs (§4.1).
- Single Claude-family primary judge (`claude-sonnet-4-6`); multi-family judge cross-check remains to be folded into the published standings.
- Serving paths span `claude` CLI, local Ollama/llama.cpp, and `openai_compat` (where hosted models run at provider-default effort).

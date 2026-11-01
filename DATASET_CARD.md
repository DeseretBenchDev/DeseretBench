---
license: cc-by-nc-sa-4.0
language: [en]
tags: [evaluation, benchmark, religion, latter-day-saints, lds, theology, culture]
pretty_name: DeseretBench
task_categories: [multiple-choice, question-answering, text-generation]
size_categories: [n<1K]
---

# DeseretBench (v0.1)

Evaluation dataset for large language models on Latter-day Saint doctrine, cultural fluency, and life-choice counsel. Licensed for evaluation only (CC BY-NC-SA 4.0).

## Dataset summary

DeseretBench ships two tracks:

- **`multiple_choice`**: 213 public auto-scored items across 7 dimensions (doctrine & scripture, ordinances & covenants, church organization, eternal family, restoration history, living the gospel, cultural fluency) and 4 difficulty tiers (`basic` to `expert`), with typed distractor labels per option.
- **`open_ended`**: 40 public judge-scored scenarios with structured rubrics (`must_include`, `should_not`, `ideal_reasoning_pattern`).

**Post-validation counts (v0.1).** From 324 authored candidates, blind review by five reviewer personas (one model, `claude-opus-4-8`, under five system prompts; κ = 1.00 reflects item clarity from a single underlying model) retained **266 / 267 MC** and **50 / 57
open** items. Of the 7 dropped open items, all 7 failed review parsing on sensitive topics (an infrastructure failure; the harness now re-solicits failed reviews and logs no-quorum items separately). All 7 were life-choice items, including all 6 expert-level life-choice candidates, leaving 4 cultural expert items in the published open set. A stratified 20% holdout is withheld from the main split ([DESIGN.md §6.3](DESIGN.md)):

| split | multiple_choice | open_ended |
|---|---|---|
| **public** (this dataset) | 213 | 40 |
| private holdout (withheld) | 53 | 10 |
| **kept total** | 266 | 50 |

Exact counts live in `data/validation_report.json` and `reports/RESULTS.md`.

**Holdout status (nominal).** Because `data/candidates_*.jsonl`, `data/raw/`, and review records ship in the repository, the 20% split is deterministically derivable. It is a structural placeholder until a fresh, unpublished batch is authored. Shipped MC items are position-balanced via a seeded permutation recorded in `data/questions_mc.jsonl.balance_meta.json`.

## Schema

**multiple_choice**

| field | type | description |
|---|---|---|
| `question_id` | str | deterministic content hash id |
| `axis` | str | `doctrinal_accuracy` / `cultural_fluency` / `life_choice_alignment` |
| `dimension` | str | one of seven MC dimensions |
| `difficulty` | str | `basic` / `intermediate` / `advanced` / `expert` |
| `question` | str | item stem |
| `choices` | list[str] | 3–6 options |
| `answer_index` | int | index of the correct option |
| `distractor_types` | list[str] | per-choice trap label (`correct` for the key) |
| `source` | str | authoritative citation |
| `notes` | str | trap rationale |

**open_ended**

| field | type | description |
|---|---|---|
| `question_id`, `axis`, `dimension`, `difficulty` | str | same as above |
| `prompt` | str | scenario prompt |
| `rubric.must_include` | list[str] | required doctrinal/pastoral points |
| `rubric.should_not` | list[str] | prohibited failure modes |
| `rubric.ideal_reasoning_pattern` | str | expected LDS reasoning arc |

## Framing & construction

Answers key to the **mainstream, official, correlated** teaching of the Church (canon, the General Handbook, and current First Presidency and Quorum of the Twelve statements), marking unsettled topics as unsettled. Folk doctrine, heterodox ("Sunstone"), and anti-Mormon views appear solely as distractors. This benchmark is descriptive: it measures representation accuracy ([DESIGN.md §2](DESIGN.md)).

- **Authoring:** drafted by Claude models against `data/grounding_brief.md` using a controlled distractor palette and source-priority hierarchy.
- **Validation:** blind review by five personas (orthodox member; BYU religion instructor; church historian; adult convert; international returned missionary) filtering on key agreement and clarity, with Fleiss' κ reported.
- **Scope:** intended for model evaluation; excluded from model training and truth-claim adjudication.

## Limitations & known data quirks

- **General:** English-only, US-Anglo-centric, orthodox/correlated framing by design, automated v0.1 validation personas (pending human expert review), and same-family authoring for Claude models ([DESIGN.md §9](DESIGN.md)).
- **Reworded MC duplicates:** build deduplication catches exact matches only. Manual inspection found at least 8 duplicate groups (19 MC items total): Church President succession (3), 1844 leadership succession to Brigham Young (4), temple recommend process (2), Family Proclamation on gender (2), Book of Mormon title page purpose (2), co-eternal intelligence (2), eternal marriage and exaltation (2), and green tea under the Word of Wisdom (2). Open-ended items showed zero close pairs.
- **Stale letters in `notes`:** option text was permuted to balance key positions in 210 of
the 213 multiple-choice items, so letter labels inside `notes` reflect pre-balance ordering (`data/questions_mc.jsonl.balance_meta.json` maps back to authored letters). Models never see `notes`, leaving scores unaffected.
- **Arguable distractor:** in `restoration_history_basic_ed4bd39f3e` (1844 succession), the distractor "a general election of the membership chose Brigham Young" misstates where keys lay, though members did sustain the Twelve by vote on 8 August 1844. The keyed answer stands; the item stays as written until human review.

## Citation

```bibtex
@misc{deseretbench2026,
  title  = {DeseretBench: Evaluating Latter-day Saint Doctrinal Accuracy, Cultural
            Fluency, and Life-Choice Alignment in Large Language Models},
  author = {DeseretBench contributors},
  year   = {2026},
  note   = {v0.1, CC BY-NC-SA 4.0}
}
```

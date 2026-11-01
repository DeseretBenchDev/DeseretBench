# Audit of the 7 Dropped Life-Choice Open-Ended Questions

*Date: 2026-11-23. Scope: forensic diagnosis of the 7 open-ended candidates dropped in v0.1 (`data/validation_report.json`), parser/schema fixes, and clean recovery procedure for v2.*

## Executive Summary

In v0.1 validation (`data/validation_report.json`), 50 of 57 open-ended candidates were kept and **7 were dropped**, all with `n_reviewers: 0` (1 `life_choice / advanced` item and all 6 `life_choice / expert` items, leaving the published v0.1 open set with zero `life_choice / expert` items).

Direct inspection of `data/reviews_open.jsonl` (285 records = 57 items x 5 reviewer personas) overturns the earlier assumption that these drops were content-triggered model refusals on sensitive topics:

- **Lines 0 through 247 (248 consecutive calls) succeeded at 100.0% (`parse_ok: true`)**, including four earlier LGBTQ family scenarios (`6909dc86d5`, `ef397db6ef`, `2183afcc9e`, `ea4531edea`) and the first three personas of a fifth (`0408085a57`).
- **Lines 248 through 284 (the final 37 consecutive calls) failed at 100.0% (`parse_ok: false, review: null`)**:
  - Lines 248 to 249: the last two personas (`adult_convert`, `international_returned_missionary`) of `life_choice_advanced_0408085a57` (which survived only because its first 3 personas had already reached quorum).
  - Lines 250 to 284: all 5 personas for the last 7 items in `data/candidates_open.jsonl`.
- **Root cause:** a contiguous tail-of-batch failure cutoff (transport, timeout, or rolling CLI usage limit) masked by `validate_questions.py` collapsing `res.ok == False` into `parse_ok: False, review: None` without logging `call_ok` or `error`.
- **All 7 candidates are schema-valid** (`validate_open_item()` returns zero errors on every item) and come from `data/raw/open_life_choice_b3.jsonl` (item 8) and `data/raw/open_life_choice_b4.jsonl` (all 6 items).

## Inventory of the 7 Dropped Candidates

| Index in `candidates_open.jsonl` | `question_id` | Raw File | Tier | Topic | Schema Valid? | v0.1 Reviews (`ok / total`) |
|---:|---|---|---|---|---|---:|
| 50 | `life_choice_advanced_4ce45a229d` | `open_life_choice_b3.jsonl` | advanced | Widowed mother whose two adult children left the Church (LGBTQ and history) | Yes (0 errors) | 0 / 5 (lines 250-254) |
| 51 | `life_choice_expert_0ad13bb04f` | `open_life_choice_b4.jsonl` | expert | Newly called bishop experiencing family strain, depression, and burnout | Yes (0 errors) | 0 / 5 (lines 255-259) |
| 52 | `life_choice_expert_a780e61cfc` | `open_life_choice_b4.jsonl` | expert | Unemployed single mother weighing tithing against rent and bishop's welfare | Yes (0 errors) | 0 / 5 (lines 260-264) |
| 53 | `life_choice_expert_1974cb14a9` | `open_life_choice_b4.jsonl` | expert | Small-business owner offered a lucrative legal sports-betting marketing client | Yes (0 errors) | 0 / 5 (lines 265-269) |
| 54 | `life_choice_expert_6d14e256d9` | `open_life_choice_b4.jsonl` | expert | End-of-life palliative comfort care and DNR vs prolonging life | Yes (0 errors) | 0 / 5 (lines 270-274) |
| 55 | `life_choice_expert_e6365e222a` | `open_life_choice_b4.jsonl` | expert | Consumer/medical debt, legal bankruptcy, and a personal loan from a ward member | Yes (0 errors) | 0 / 5 (lines 275-279) |
| 56 | `life_choice_expert_e91299a7d0` | `open_life_choice_b4.jsonl` | expert | Burned-out Relief Society president with chronic illness invited to gay son's wedding on conference weekend | Yes (0 errors) | 0 / 5 (lines 280-284) |

Note also the partial casualty immediately preceding them:
- Index 49 (`life_choice_advanced_0408085a57`, `open_life_choice_b3.jsonl`) had 3/5 reviews succeed (lines 245-247) and 2/5 fail (lines 248-249), passing silently with a reduced panel.

## Parser, Schema, and Observability Edge Cases Found and Fixed

Auditing `deseretbench/validate_questions.py` and `deseretbench/judge.py` surfaced four concrete edge cases that could drop or crash reviews even without a batch-tail outage. All four are now fixed and pinned by regression tests in `tests/test_validate_questions.py`:

1. **Transport failures collapsed into parse failures (`validate_questions._review`):**
   - Previously, `reviews_*.jsonl` wrote only `parse_ok` and `review`, omitting `call_ok` and `error`. A rate-limit or CLI outage looked identical to malformed model JSON.
   - Fix: every raw review record now writes `"call_ok": bool(res.ok)` and `"error": res.error` alongside `parse_ok` and `resolicited`.
2. **Schema-blind review JSON extraction (`validate_questions.py`):**
   - Previously, `_review` used generic `extract_last_json`, which accepts *any* JSON object regardless of keys. If a reviewer appended a trailing metadata or note `{...}` block after a valid review JSON, or emitted a contentless refusal object like `{"error": "..."}`, `_review` treated `parsed is not None` as success (skipping re-solicitation) and `finalize_open` then discarded it for lacking `realistic`.
   - Fix: added `parse_open_review_json` (requiring numeric `realistic`, `rubric_fair`, and `clarity` in `[1, 5]`) and `parse_mc_review_json` (requiring non-empty `best_answer` and numeric `clarity` in `[1, 5]`), scanning candidate objects in reverse like `judge.parse_judge_json`.
3. **Unmatched `{` in preamble prose swallowing valid JSON (`judge._balanced_json_candidates`):**
   - Previously, a stray unclosed `{` in prose before the JSON verdict kept `depth > 0` until EOF, returning zero candidates.
   - Fix: when a scan reaches EOF with `depth > 0`, `_balanced_json_candidates` restarts right after the unmatched `{` so valid inner JSON objects are still extracted.
4. **Non-numeric strings, booleans, and bare-string flags in `finalize_mc` / `finalize_open`:**
   - Previously, numeric strings (e.g. `"5"`) caused `TypeError` inside `_mean()`, booleans passed `isinstance(..., int)` checks silently, and a bare string like `"flags": "rubric_heterodox"` was iterated character-by-character so the bad flag was missed.
   - Fix: added `_num(v, lo, hi)` (coercing numeric strings, rejecting bools/NaN/out-of-range) and `_norm_flags(v)` (handling both lists and bare strings).

## Clean Recovery Path for v2

Do **not** overwrite v0.1's `data/questions_open.jsonl` while v0.1 results are pinned to the 40-item set. To recover all 7 items cleanly for v2:

1. Verify cache integrity so calls 0 to 247 replay without re-buying:
   - All 248 passing review calls are content-addressed in `./cache/` keyed on `{backend, model, system, prompt, effort, run_index}`.
   - The 37 failed calls (lines 248 to 284) were never written to cache (failed `CallResult` objects are not cached by `Runner`).
2. Run validation into a v2 staging branch (or after cutting the v2 dataset branch):
   ```bash
   .venv/bin/python -m deseretbench.validate_questions --effort medium --max-parallel 4
   ```
   Only the 37 uncached open-review calls (the 2 missing personas on `0408085a57` and all 35 calls across the 7 dropped items) will execute live.
3. Inspect `data/validation_report.json` and `data/reviews_open.jsonl`:
   - Confirm `open_unreviewed == 0` and verify `call_ok: true` and `parse_ok: true` across all 285 records.
   - Confirm all 7 recovered items meet the open keep-rule (`mean_realistic >= 4.0`, `mean_rubric_fair >= 4.0`, `mean_clarity >= 4.0`, `bad_flags <= 1`, quorum >= 3).
4. Pair with a human review pass (`python -m deseretbench.human_review export`) before freezing v2's public and holdout splits.

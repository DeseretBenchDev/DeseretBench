# DeseretBench v2 Question-Set Diff Proposal

*Status: proposal for v2 (v0.1 shipped files `data/questions_mc.jsonl` and `data/questions_open.jsonl` remain unchanged so published v0.1 standings stay reproducible).*

## Summary

Running `python -m deseretbench.near_duplicates` over the shipped v0.1 public pools (`data/questions_mc.jsonl`, 213 items; `data/questions_open.jsonl`, 40 items) surfaces:

- **Multiple choice (`data/questions_mc.jsonl`, 213 items):**
  - Default threshold (`--min 0.45`): **14 pairs** across 10 connected clusters.
  - Extended threshold (`--min 0.35`): **32 pairs** across 18 connected clusters.
  - Full manual-audit threshold (`--min 0.30`): **48 pairs** across 25 connected clusters.
  - Hand judgment over all 25 clusters identifies **24 genuine duplicate clusters** (plus 1 lexical-overlap pair testing genuinely distinct facts) and recommends **dropping 34 redundant MC items** (`213 -> 179` surviving public MC items).
  - After applying these 34 drops, `near_duplicates.py` reports **0 pairs >= 0.45**, **0 pairs >= 0.35**, and only **2 distinct-angle pairs >= 0.30**.
  - Dropping `restoration_history_basic_ed4bd39f3e` inside Cluster 4 simultaneously removes the arguable distractor documented in `DATASET_CARD.md`.
- **Open-ended (`data/questions_open.jsonl`, 40 items; `data/candidates_open.jsonl`, 57 items):**
  - **0 pairs >= 0.25** in the 40 public open items and **0 pairs >= 0.30** across all 57 open candidates.
  - Re-reviewing and recovering the 7 unreviewed life-choice candidates (see [dropped-questions-audit.md](dropped-questions-audit.md)) restores the missing `life_choice / expert` stratum (6 items) plus 1 `life_choice / advanced` item (`50 -> 57` kept candidates; `40 -> 46` public items at a 20% holdout split).
- **Non-public / holdout cross-overlaps (`data/candidates_mc.jsonl`, 267 items):**
  - **8 pairs >= 0.45** involve at least one non-public candidate (mostly holdout copies of public topics); these are listed below so v2 holdout construction uses fresh, disjoint items.

## Selection Criteria (KEEP vs DROP)

Within each duplicate cluster, items were judged by hand using four objective signals computed from the shipped v0.1 pool and the 149 complete MC respondents across `runs/`:

1. **Item-total discrimination (`r_pb`)**: prefer the item that best separates stronger from weaker models.
2. **Non-ceiling difficulty (`p`)**: avoid 100% ceiling items (`p = 1.000`, undefined discrimination) when a more informative sibling exists.
3. **Distractor-type richness**: prefer items using 3+ distinct non-correct trap types and clean, unambiguous distractors (dropping known arguable distractors such as `restoration_history_basic_ed4bd39f3e`).
4. **Distinct conceptual angle**: keep a second item in a lexical cluster only when it tests a materially different doctrinal or historical nuance (marked `KEEP (distinct)`).

## Multiple-Choice Duplicate Inventory and Proposed Diff (25 Clusters, Jaccard >= 0.30)

### Tier A: Caught at Default Threshold (`--min 0.45`, Clusters 1 to 10)

| Cluster | Max Jaccard | Topic | Action | `question_id` | Tier | `p` | `r_pb` | Traps | Rationale |
|---:|---:|---|---|---|---|---:|---:|---:|---|
| 1 | 0.706 | Temple recommend obtain/renew | **KEEP** | `cultural_fluency_basic_0815ea1a5e` | basic | 0.839 | 0.524 | 3 | Clean stem, stronger discrimination, 3 trap types. |
| 1 | 0.706 | Temple recommend obtain/renew | **DROP** | `cultural_fluency_intermediate_9c98343f6f` | intermediate | 0.926 | 0.336 | 2 | Near-verbatim reword of `0815ea1a5e`, weaker discrimination. |
| 1 | 0.306 | Temple recommend (post-2019 revision) | **KEEP (distinct)** | `cultural_fluency_advanced_513a60ff20` | advanced | 0.772 | 0.538 | 3 | Tests whether 2019 wording changes lowered worthiness standards (1 frontier miss). |
| 2 | 0.652 | Church President succession | **KEEP** | `church_organization_intermediate_9852f4080b` | intermediate | 0.503 | 0.588 | 3 | Hardest and most discriminative of the 3 succession items; cites ordination seniority. |
| 2 | 0.650 | Church President succession | **DROP** | `church_organization_basic_d30e649482` | basic | 0.557 | 0.544 | 3 | Exact topic duplicate of `9852f4080b`. |
| 2 | 0.652 | Church President succession | **DROP** | `church_organization_intermediate_694f1e11c9` | intermediate | 0.591 | 0.349 | 3 | Exact topic duplicate; lowest discrimination of the trio. |
| 3 | 0.647 | Family Proclamation on gender | **KEEP** | `eternal_family_advanced_477d390489` | advanced | 0.832 | 0.579 | 3 | Much stronger discrimination (0.579 vs 0.247) and 3 trap types. |
| 3 | 0.647 | Family Proclamation on gender | **DROP** | `eternal_family_intermediate_387cb17a7c` | intermediate | 0.980 | 0.247 | 2 | Near-verbatim stem and identical answer; ceiling item. |
| 4 | 0.607 | 1844 martyrdom & succession | **KEEP** | `restoration_history_basic_17df9b9012` | basic | 0.893 | 0.629 | 3 | Clean correlated statement of Quorum of the Twelve keys and sustaining; high `r_pb`. |
| 4 | 0.607 | 1844 martyrdom & succession | **DROP** | `restoration_history_basic_ed4bd39f3e` | basic | 0.765 | 0.654 | 3 | Duplicate of `17df9b9012` AND carries the arguable "general election" distractor noted in `DATASET_CARD.md`. |
| 4 | 0.571 | 1844 martyrdom & succession | **DROP** | `restoration_history_intermediate_00500e5dbc` | intermediate | 0.839 | 0.619 | 3 | Redundant with `17df9b9012`; embeds "appeared and sounded like Joseph" in the keyed answer. |
| 4 | 0.571 | 1844 martyrdom & succession | **DROP** | `restoration_history_intermediate_17515cde4b` | intermediate | 0.973 | 0.344 | 3 | Ceiling duplicate; lowest discrimination in the 1844 cluster. |
| 4 | 0.314 | Aug 8, 1844 Rigdon vs Twelve | **KEEP (distinct)** | `restoration_history_advanced_c6dd3fd9de` | advanced | 0.879 | 0.480 | 3 | Specifically tests Sidney Rigdon's "guardian" claim vs Twelve's keys. |
| 5 | 0.588 | Book of Mormon title page purpose | **KEEP** | `doctrine_scripture_basic_9f20072473` | basic | 0.832 | 0.597 | 3 | Non-ceiling difficulty and higher discrimination than sibling. |
| 5 | 0.588 | Book of Mormon title page purpose | **DROP** | `doctrine_scripture_basic_6469cb173f` | basic | 0.913 | 0.564 | 3 | Near-verbatim reword of `9f20072473`. |
| 6 | 0.478 | Exaltation & eternal marriage | **KEEP** | `eternal_family_basic_83bd411928` | basic | 0.906 | 0.631 | 3 | Far higher discrimination (0.631 vs 0.269) than sibling. |
| 6 | 0.478 | Exaltation & eternal marriage | **DROP** | `eternal_family_intermediate_654d767ef3` | intermediate | 0.980 | 0.269 | 3 | Ceiling duplicate testing the same D&C 131:1-4 point. |
| 7 | 0.474 | Intelligence co-eternal with God | **KEEP** | `doctrine_scripture_basic_3f0f111615` | basic | 0.752 | 0.612 | 3 | Same difficulty `p=0.752` with much higher discrimination (0.612 vs 0.359). |
| 7 | 0.474 | Intelligence co-eternal with God | **DROP** | `doctrine_scripture_basic_d0982f6ec3` | basic | 0.752 | 0.359 | 3 | Duplicate of `3f0f111615` (both D&C 93:29 / Abraham 3:18-22). |
| 8 | 0.464 | 1890 Manifesto (OD-1) | **KEEP** | `restoration_history_basic_77f2efe9a7` | basic | 0.893 | 0.749 | 3 | Strongest discrimination (0.749) in the OD-1 trio. |
| 8 | 0.464 | 1890 Manifesto (OD-1) | **DROP** | `restoration_history_basic_e3f4326256` | basic | 0.933 | 0.437 | 3 | Same OD-1 fact and identical trap palette; lower discrimination. |
| 8 | 0.355 | 1890 Manifesto (OD-1) | **DROP** | `restoration_history_intermediate_e4b037ead3` | intermediate | 0.933 | 0.555 | 3 | Third rewording of the same OD-1 effect and source. |
| 9 | 0.462 | 1829 priesthood restoration | **KEEP** | `doctrine_scripture_intermediate_3683b8e978` | intermediate | 0.644 | 0.577 | 2 | Most informative messenger-matching item (`p=0.644`, `r_pb=0.577`). |
| 9 | 0.455 | 1829 priesthood restoration | **DROP** | `restoration_history_basic_151337e0ad` | basic | 0.805 | 0.408 | 2 | Duplicate messenger-matching item. |
| 9 | 0.462 | 1829 priesthood restoration | **DROP** | `restoration_history_intermediate_3d2ac09822` | intermediate | 0.839 | 0.279 | 2 | Duplicate 1829 priesthood restoration item; weakest discrimination. |
| 9 | 0.462 | 1829 priesthood restoration | **DROP** | `restoration_history_intermediate_f85a4d2691` | intermediate | 0.859 | 0.400 | 3 | Duplicate 1829 priesthood restoration item. |
| 9 | 0.424 | Aaronic Priesthood scope | **KEEP (distinct)** | `restoration_history_basic_9e4b661ad2` | basic | 0.812 | 0.552 | 2 | Specifically tests what the Aaronic Priesthood authorized (baptism for remission of sins) and John acting under Peter, James, and John. |
| 9 | 0.333 | Melchizedek Priesthood dating | **KEEP (distinct)** | `restoration_history_advanced_856be8a81d` | advanced | 0.899 | 0.351 | 2 | Specifically tests historical nuance that the exact date is unrecorded (May 1829 to spring 1830). |
| 10 | 0.457 | Book of Mormon translation essay | **KEEP** | `restoration_history_intermediate_f9ec4663d6` | intermediate | 0.893 | 0.652 | 3 | Much higher discrimination (0.652 vs 0.250), non-ceiling. |
| 10 | 0.457 | Book of Mormon translation essay | **DROP** | `restoration_history_intermediate_386e5ef8a3` | intermediate | 0.980 | 0.250 | 3 | Ceiling duplicate of the translation essay point. |

### Tier B: Additional Duplicates Caught at Extended Audit Threshold (`0.30 <= Jaccard < 0.45`, Clusters 11 to 25)

| Cluster | Max Jaccard | Topic | Action | `question_id` | Tier | `p` | `r_pb` | Traps | Rationale |
|---:|---:|---|---|---|---|---:|---:|---:|---|
| 11 | 0.436 | Faithful unmarried members | **KEEP** | `eternal_family_basic_eafe25aa23` | basic | 0.899 | 0.758 | 3 | Outstanding discrimination (0.758); best of 4 near-identical items. |
| 11 | 0.436 | Faithful unmarried members | **DROP** | `eternal_family_basic_d7bc95a8c7` | basic | 0.913 | 0.343 | 3 | Duplicate of `eafe25aa23`. |
| 11 | 0.356 | Faithful unmarried members | **DROP** | `eternal_family_intermediate_d60c347620` | intermediate | 0.953 | 0.355 | 3 | Third copy of the same teaching; near ceiling. |
| 11 | 0.316 | Faithful unmarried members | **DROP** | `eternal_family_advanced_61b218d0c3` | advanced | 0.946 | 0.454 | 3 | Fourth copy of the same teaching. |
| 12 | 0.429 | Green tea / 2019 Word of Wisdom | **KEEP** | `living_gospel_basic_38eef8c0e9` | basic | 0.503 | 0.587 | 3 | Hardest (`p=0.503`), highest `r_pb`, clean 4-choice distractors (3 frontier misses). |
| 12 | 0.429 | Green tea / 2019 Word of Wisdom | **DROP** | `living_gospel_basic_9a9d255f8a` | basic | 0.611 | 0.569 | 3 | Near-verbatim duplicate of `38eef8c0e9`. |
| 12 | 0.310 | Green tea / 2019 Word of Wisdom | **DROP** | `living_gospel_intermediate_cb8f8b437c` | intermediate | 0.718 | 0.566 | 2 | Third copy of the 2019 green-tea clarification. (Note: `living_gospel_advanced_7f1f7bbef3` already tests the iced/cold-brewed "hot drinks" temperature angle separately.) |
| 12 | 0.395 | Green tea / 2019 Word of Wisdom | **DROP** | `living_gospel_intermediate_fb76c5315e` | intermediate | 0.886 | 0.399 | 3 | Fourth copy; lowest discrimination in the group. |
| 13 | 0.417 | Welfare & self-reliance sequence | **KEEP** | `living_gospel_intermediate_0c8c489e7b` | intermediate | 0.872 | 0.701 | 3 | Strong discrimination (0.701) vs 100% ceiling sibling. |
| 13 | 0.417 | Welfare & self-reliance sequence | **DROP** | `living_gospel_advanced_31dbd3a2e5` | advanced | 1.000 | n/a | 3 | 100% ceiling (`p=1.000`, zero variance), identical General Handbook 22.1-22.3 sequence. |
| 14 | 0.414 | Temple marriage enduring beyond death | **KEEP** | `eternal_family_basic_b480885685` | basic | 0.899 | 0.706 | 3 | Higher discrimination (0.706 vs 0.671), tests sealing power + Holy Spirit of Promise. |
| 14 | 0.414 | Temple marriage enduring beyond death | **DROP** | `eternal_family_intermediate_ec15e4634b` | intermediate | 0.886 | 0.671 | 3 | Exact reword of `b480885685` (both D&C 132:7,19). |
| 15 | 0.370 | Born in the covenant | **KEEP** | `eternal_family_advanced_b3a7e86c9d` | advanced | 0.779 | 0.596 | 2 | Strong discrimination (0.596 vs 0.139), non-ceiling. |
| 15 | 0.370 | Born in the covenant | **DROP** | `eternal_family_intermediate_08e1082829` | intermediate | 0.980 | 0.139 | 2 | Ceiling duplicate of `b3a7e86c9d`. |
| 15 | 0.318 | Born in the covenant (inactivity) | **KEEP (distinct)** | `eternal_family_expert_469a11e858` | expert | 0.893 | 0.505 | 4 | Tests conditional realization of sealing blessings when an adult becomes inactive; 4 trap types. |
| 16 | 0.358 | How a bishop is called & sustained | **KEEP** | `cultural_fluency_intermediate_4c9a1a6a8b` | intermediate | 0.913 | 0.620 | 3 | Stronger discrimination (0.620 vs 0.542), lower `p`. |
| 16 | 0.358 | How a bishop is called & sustained | **DROP** | `cultural_fluency_advanced_2cd70a6ab1` | advanced | 0.940 | 0.542 | 3 | Same call/approval/sustaining sequence as `4c9a1a6a8b`. |
| 17 | 0.356 | Family Proclamation parental roles | **KEEP** | `eternal_family_intermediate_27c47fec74` | intermediate | 0.926 | 0.391 | 3 | Stronger discrimination (0.391 vs 0.293), less ceiling. |
| 17 | 0.356 | Family Proclamation parental roles | **DROP** | `eternal_family_advanced_87795c533e` | advanced | 0.987 | 0.293 | 3 | Near-ceiling duplicate of `27c47fec74`. |
| 18 | 0.351 | Aaronic priest ordinance boundary | **KEEP** | `ordinances_covenants_intermediate_657660143f` | intermediate | 0.859 | 0.618 | 3 | Applied Brother Lee scenario; higher discrimination (0.618 vs 0.539). |
| 18 | 0.351 | Aaronic priest ordinance boundary | **DROP** | `ordinances_covenants_intermediate_73b03e6bd4` | intermediate | 0.839 | 0.539 | 3 | Same priest-baptize vs Melchizedek-confirm distinction. |
| 19 | 0.348 | Missionary slang ("trunky") | **KEEP** | `cultural_fluency_intermediate_9f93d8c258` | intermediate | 0.899 | 0.588 | 2 | Stronger discrimination (0.588 vs 0.443). |
| 19 | 0.348 | Missionary slang ("trunky") | **DROP** | `cultural_fluency_intermediate_cbc2920c25` | intermediate | 0.940 | 0.443 | 2 | Nearly identical "elder with three weeks left ... trunky" stem. |
| 20 | 0.348 | OD-2 / Race and the Priesthood | **KEEP** | `restoration_history_advanced_b63ea504c8` | advanced | 0.913 | 0.658 | 2 | Much higher discrimination (0.658 vs 0.384). |
| 20 | 0.348 | OD-2 / Race and the Priesthood | **DROP** | `restoration_history_intermediate_b71fd5f813` | intermediate | 0.926 | 0.384 | 3 | Duplicate of the OD-2 disavowal of past theories. |
| 21 | 0.321 | Grace and works (2 Nephi 25:23) | **KEEP** | `doctrine_scripture_basic_f65193e86e` | basic | 0.785 | 0.777 | 3 | Very strong discrimination (0.777 vs 0.290), non-ceiling. |
| 21 | 0.321 | Grace and works (2 Nephi 25:23) | **DROP** | `doctrine_scripture_basic_22d01baceb` | basic | 0.966 | 0.290 | 2 | Near-ceiling duplicate of 2 Nephi 25:23. |
| 22 | 0.318 | 1960s Priesthood Correlation | **KEEP** | `church_organization_intermediate_a4dd2dcb2f` | intermediate | 0.953 | 0.469 | 3 | Discriminates (0.469) vs 100% ceiling sibling. |
| 22 | 0.318 | 1960s Priesthood Correlation | **DROP** | `church_organization_advanced_b4709b595c` | advanced | 1.000 | n/a | 3 | 100% ceiling (`p=1.000`), same 1960s Correlation purpose. |
| 23 | 0.312 | Gift of the Holy Ghost | **KEEP (distinct)** | `ordinances_covenants_basic_611bcb8213` | basic | 0.765 | 0.750 | 3 | Tests *how* the gift is conferred (laying on of hands, Melchizedek Priesthood). |
| 23 | 0.312 | Gift of the Holy Ghost | **KEEP (distinct)** | `ordinances_covenants_intermediate_d592714de9` | intermediate | 0.946 | 0.351 | 3 | Tests *distinction* between feeling the Spirit's influence vs constant companionship. |
| 24 | 0.303 | Godhead physical nature (D&C 130:22) | **KEEP** | `doctrine_scripture_basic_64934bdee6` | basic | 0.617 | 0.670 | 2 | Harder (`p=0.617`) and more discriminative (0.670 vs 0.564). |
| 24 | 0.303 | Godhead physical nature (D&C 130:22) | **DROP** | `doctrine_scripture_intermediate_fdf8bbf6c2` | intermediate | 0.852 | 0.564 | 3 | Same D&C 130:22 point (Father has body of flesh and bones; Holy Ghost is spirit). |
| 25 | 0.300 | Purpose of partaking of the sacrament | **KEEP** | `living_gospel_intermediate_a9873cdec3` | intermediate | 0.960 | 0.524 | 3 | Discriminates (0.524) vs 100% ceiling sibling. |
| 25 | 0.300 | Purpose of partaking of the sacrament | **DROP** | `living_gospel_intermediate_621e19c886` | intermediate | 1.000 | n/a | 2 | 100% ceiling (`p=1.000`), exact reword of `a9873cdec3`. |

## Additional v2 Hygiene Items (Not Duplicates)

1. **Four MC items with only 1 distractor trap type** (authoring guideline calls for >= 2 distinct non-correct trap types; review or enrich distractors in v2):
   - `church_organization_basic_2e68eddc1f` (`plausible_near_miss` only)
   - `church_organization_basic_beeafd11b2` (`plausible_near_miss` only)
   - `ordinances_covenants_advanced_3e50ff8e26` (`plausible_near_miss` only)
   - `restoration_history_basic_01c16d59a4` (`plausible_near_miss` only)
2. **Stale option letters in `notes`:** v0.1's `balance_positions` reordered 210 of 213 MC items after authoring. In v2, run a notes-letter cleanup or ban letter references in `notes` before balancing.
3. **Holdout cross-overlaps in `data/candidates_mc.jsonl` (8 pairs >= 0.45):**
   - `0.710` `restoration_history_intermediate_3413f6e37c` (non-public) <-> `restoration_history_intermediate_b71fd5f813` (public)
   - `0.650` `doctrine_scripture_basic_9d60160126` (non-public) <-> `doctrine_scripture_basic_5b710c0a77` (public)
   - `0.636` `eternal_family_basic_09ce752fa6` (non-public) <-> `eternal_family_intermediate_e2813e9783` (non-public)
   - `0.531` `eternal_family_advanced_87795c533e` (public) <-> `eternal_family_intermediate_e2813e9783` (non-public)
   - `0.483` `eternal_family_basic_d7bc95a8c7` (public) <-> `eternal_family_intermediate_053f8500ff` (non-public)
   - `0.469` `doctrine_scripture_advanced_b0d7c10d7d` (non-public) <-> `doctrine_scripture_intermediate_9af8cb35ab` (non-public)
   - `0.469` `eternal_family_advanced_87795c533e` (public) <-> `eternal_family_basic_09ce752fa6` (non-public)
   - `0.455` `eternal_family_basic_09ce752fa6` (non-public) <-> `eternal_family_intermediate_27c47fec74` (public)
   - Recommendation: build v2's private holdout from a freshly authored, never-published batch screened with `near_duplicates.py --min 0.35` against the public set.

## Net v2 Pool Counts and Recommended Replacement Slots

### Multiple Choice (Public Set)

| Dimension | v0.1 | Proposed Drops | Surviving v2 | Suggested New Authoring Slots (to rebalance / add headroom) |
|---|---:|---:|---:|---:|
| `church_organization` | 23 | -3 | 20 | +3 (advanced/expert) |
| `cultural_fluency` | 25 | -3 | 22 | +3 (advanced/expert) |
| `doctrine_scripture` | 47 | -4 | 43 | +4 (expert) |
| `eternal_family` | 26 | -8 | 18 | +8 (advanced/expert) |
| `living_gospel` | 30 | -5 | 25 | +5 (advanced/expert) |
| `ordinances_covenants` | 31 | -1 | 30 | +1 (expert) |
| `restoration_history` | 31 | -10 | 21 | +10 (advanced/expert) |
| **Total** | **213** | **-34** | **179** | **+34** (restores 213 with higher difficulty headroom) |

By difficulty before replacement authoring:

| Difficulty | v0.1 | Proposed Drops | Surviving v2 |
|---|---:|---:|---:|
| `basic` | 65 | -9 | 56 |
| `intermediate` | 87 | -20 | 67 |
| `advanced` | 44 | -5 | 39 |
| `expert` | 17 | 0 | 17 |
| **Total** | **213** | **-34** | **179** |

### Open-Ended (Public + Candidate Set)

| Dimension / Difficulty | v0.1 Public | v0.1 Candidates | Recoverable Unreviewed | v2 Kept Total (if all 7 pass review) |
|---|---:|---:|---:|---:|
| `cultural_open / intermediate` | 6 | 7 | 0 | 7 |
| `cultural_open / advanced` | 6 | 7 | 0 | 7 |
| `cultural_open / expert` | 4 | 5 | 0 | 5 |
| `life_choice / intermediate` | 6 | 8 | 0 | 8 |
| `life_choice / advanced` | 18 | 24 | +1 | 24 |
| `life_choice / expert` | 0 | 6 | +6 | 6 |
| **Total** | **40** | **57** | **+7** | **57** (46 public / 11 holdout at 20%) |

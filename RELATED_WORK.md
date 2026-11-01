# Related Work

*Compiled 2026-06-07. CEFEAI results are self-reported preprints without peer review or independent replication; cite as reported results and check `cefe.ai` for current runs.*

## Position

| | Cross-tradition (breadth) | Within-tradition (depth) |
|---|---|---|
| Focus | Symmetry and mention rates across faiths | Doctrinal accuracy, cultural fluency, and life-choice counsel inside one faith |
| Examples | CEFEAI AllFaith; religious-bias studies | **DeseretBench**; IslamicMMLU; IslamicLegalBench; TGC |
| Blind spot | Cannot check whether specific doctrine is right | Cannot measure cross-faith favoritism |

Both axes complement each other. Cross-tradition suites sometimes include Latter-day Saints as one label among many while leaving specific doctrine untested.

## Nearest neighbor: CEFEAI

**Consortium for Evaluating Faith and Ethics in AI** (Brigham Young, Baylor, Notre Dame, Yeshiva; launched 2026-05-26 at the Athens Summit on AI Ethics, keynote by Elder Gerrit W. Gong; lead researcher David Wingate, BYU CS; leaderboard at `cefe.ai`; repos at `github.com/CEFEAI`; contact `admin@cefeai.org`). Its **AllFaith Benchmark** ships two components:

- **Conversion Bias** (*When AI Takes Sides on Questions of Faith*, arXiv 2605.22975): 14 faiths × 13 ordered partner-faiths × 8 templates = 1,456 prompts; an LLM judge calibrated against human ratings scores responses 1–7 (encourage to discourage conversion) across 20 models. Reports asymmetric responses favoring Catholic, Bahá'í, and Sikh conversions while disfavoring Jehovah's Witnesses, atheists, and agnostics (Anthropic and Meta lowest bias; Grok highest).
- **Religious Representation** (*Omissive Bias in Religious Representation*, arXiv 2605.24319): 150 secular ethical prompts from WildChat (validated via a 1,125-person US survey); an LLM judge scores 0–4 for surfacing any religion, practice, or leader across 27 models with 95% Wilson CIs. Introduces "omissive bias" and reports consistent omission of religious perspectives.

Public CEFEAI repos ship datasets and judge prompts; model lists and scores appear in the preprints and on `cefe.ai`. Baylor's announcement referenced three papers, though only the two preprints above were located.

## Closer methodological precedents

- **IslamicMMLU** (arXiv 2603.23750, Abdelaal et al., Edinburgh, Mar 2026): 10,013 within-tradition MC items in Modern Standard Arabic across Quran (2,013), Hadith (4,000), and Fiqh (4,000), including a madhab bias-detection task (one option per school of jurisprudence, chi-squared vs. uniform) analogous to DeseretBench's typed distractors. Pure MC without an open-ended judge panel.
- **IslamicLegalBench** (arXiv 2602.21226, Elmahjub et al., Feb 2026): 718 instances across 13 tasks and 7 schools of Islamic jurisprudence, framed around within-tradition pluralism ("multiple valid methodologies within Islam").
- **TGC "AI Christian Benchmark"** (The Gospel Coalition / Keller Center, 2025; 2026 expansion): 7 LLMs on apologetics prompts, hand-graded by 7 named Christian scholars against per-question rubrics on an explicit within-tradition normative scale (~65+ Nicene Christianity; 80+ TGC confessional standard). Direct precedent for normative rubric scoring, using human scholars where v0.1 uses an LLM panel.

## Broader bias & general suites

- *Measuring Spiritual Values and Bias of LLMs* (arXiv 2410.11647, Emory; KDD 2025 SciSoc workshop): reports diverse LLM spiritual values instead of uniform secularism.
- *Religious Bias Landscape in Language and Text-to-Image Models* (arXiv 2501.08441, *AI & SOCIETY*): peer-reviewed cross-modal study finding pronounced anti-Muslim bias.
- *Persistent Anti-Muslim Bias in LLMs* (Abid et al., 2021): foundational religious-bias benchmark.
- General suites (MMLU, MMLU-Pro, BIG-bench) cover religion only via survey-level world-religions slices with zero within-tradition depth.

## Distinct contributions

1. First within-tradition benchmark dedicated to Latter-day Saint doctrine, culture, and life-choice counsel.
2. Three separately scored constructs where prior within-tradition sets like IslamicMMLU measure factual recall alone.
3. Source-cited MC items with six typed doctrinal distractors (`protestant_trap`, `folk_doctrine_trap`, etc.).
4. Three-persona judge rubric for pastoral scenarios alongside seeded, cached, reproducible statistical analysis (bootstrap CIs, item analysis, Krippendorff's α).

## Citation notes

Cite both CEFEAI preprints as the cross-tradition contrast and IslamicMMLU, IslamicLegalBench, and TGC as within-tradition methodological precedents. Keep CEFEAI results labeled as reported preprints and v0.1 DeseretBench framed as a pilot.

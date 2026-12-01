# DeseretBench documentation

Structured in four [Diátaxis](https://diataxis.fr/) sections below.

## Tutorials

- [Your first DeseretBench run](tutorials/first-run.md): clean clone to results on a small cheap slice.

## How-to guides

- [Add a model to the cohort](how-to/add-a-model.md)
- [Run any hosted model (OpenAI/Grok/DeepSeek/...)](how-to/run-any-model.md)
- [Run the framed edition](how-to/run-the-framed-edition.md)
- [Run a human review round](how-to/run-a-human-review-round.md)
- [Score stored answers with a second judge family](how-to/score-with-a-second-judge.md)
- [Add a faith pack (a new tradition)](how-to/add-a-faith-pack.md)
- [Add or revise questions](how-to/add-questions.md)
- [Re-analyze without re-running models](how-to/rerun-analysis.md)
- [Regenerate the reports and one-pager](how-to/regenerate-reports.md)
- [Run the judge cross-check](how-to/run-judge-crosscheck.md)
- [Recover an interrupted run](how-to/recover-interrupted-run.md)
- [Release checklist](how-to/release-checklist.md)

## Reference

- [Command-line interfaces](reference/cli.md): runnable modules and flags
- [Configuration](reference/configuration.md): `models.yaml`, `run_config.yaml`, `pyproject.toml`
- [The response cache](reference/cache.md): layout, key tuple, guards, invalidation
- [Data formats](reference/data-formats.md): record schemas
- [Scripts](reference/scripts.md): wave-loop wrappers
- [Glossary](reference/glossary.md)

## Explanation

- [Why typed distractors](explanation/why-typed-distractors.md)
- [How the judge is designed (and its biases)](explanation/judge-design.md)
- [Measurement integrity](explanation/measurement-integrity.md): threat model and mitigations
- [The statistics, justified](explanation/statistics.md)
- [The holdout stance](explanation/holdout-stance.md)
- [The v0.1 audit, 3 July 2026](explanation/2026-07-v0.1-audit.md): findings and score impact
- [Project philosophy](explanation/philosophy.md): FLOSS, licensing, AI authorship
- [How the benchmark idea grew](explanation/history.md): early plan and open questions

## Architecture decisions

ADRs live in [adr/](adr/), one decision per file, starting at [ADR-0001](adr/0001-record-architecture-decisions.md).

## PitmanBench & Historical Document HTR

Primary-source research reports and ML architecture specs for DeseretBench's second research pillar (1840s-1850s Pitman shorthand & 19th-century pioneer cursive HTR):

- [Pitman Shorthand Mechanics & Early LDS Shorthand Corpora](pitman/PITMAN-CORPUS-AND-SHORTHAND.md)
- [Family History Archives, Open HTR Data, and the Professional Landscape](pitman/ARCHIVES-AND-HTR-LANDSCAPE.md)
- [PitmanBench & PioneerHTR ML Architecture Blueprint](pitman/PITMANBENCH-ARCHITECTURE.md)

## Root documents

| Document | Role |
|---|---|
| [VISION.md](../VISION.md) | Principles and non-goals |
| [PAPER.md](../PAPER.md) | White paper: motivation, method, results |
| [YELLOWPAPER.md](../YELLOWPAPER.md) | Normative technical spec |
| [DESIGN.md](../DESIGN.md) | Narrative design history |
| [RELATED_WORK.md](../RELATED_WORK.md) | Faith-AI evaluation benchmarks |
| [DATASET_CARD.md](../DATASET_CARD.md) | Dataset card for the question pool |
| [REPRODUCE.md](../REPRODUCE.md) | End-to-end reproduction steps |
| [AGENTS.md](../AGENTS.md) | Contributor map (AI and human) |

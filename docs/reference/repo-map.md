# Repository Map & Task Router

Extracted from `AGENTS.md` for progressive disclosure. See [docs/README.md](../README.md) for full Diataxis documentation.

## Task Router

| Goal | Start at | Verify against |
|---|---|---|
| Change MC scoring/extraction | `deseretbench/score_mc.py` | `tests/test_pipeline.py`, [YELLOWPAPER](../../YELLOWPAPER.md) |
| Run or change Phase 2 judging | `deseretbench/judge_run.py`, `deseretbench/judge.py` | [judge-design](../explanation/judge-design.md) |
| Change additive per-model storage | `deseretbench/run_store.py` | `tests/test_pipeline.py` |
| Change statistics | `deseretbench/stats.py`, `analyze.py` | `tests/test_stats.py`, [ADR-0006](../adr/0006-statistical-testing-protocol.md) |
| Add a model | `configs/models.yaml` | [add-a-model](../how-to/add-a-model.md), [ADR-0010](../adr/0010-cohort-selection-by-cli-probe.md) |
| Run hosted models (`openai_compat`) | `configs/models.yaml` | [run-any-model](../how-to/run-any-model.md) |
| Add a new tradition pack | `python -m deseretbench.newpack <key>` | [add-a-faith-pack](../how-to/add-a-faith-pack.md) |
| Author/revise questions | `author` -> `assemble` -> `validate_questions` -> `balance_positions` | [add-questions](../how-to/add-questions.md) |
| Regenerate site / check drift | `python -m deseretbench.build_site [--check]` | `templates/*.j2`, `assets/site-data.js` |
| Work on PitmanBench / blind HTR eval | `data/pitman/pitman_spec.json`, `deseretbench/pitman/` | `tests/test_pitman.py`, `pitman/pitman-spec.js` |
| Measure framed vs neutral condition | `run_benchmark --condition framed`, `deseretbench/framing.py` | [ADR-0015](../adr/0015-framed-prompt-condition.md) |
| Run human review or second judge | `deseretbench/human_review.py`, `deseretbench/second_judge.py` | [DESIGN](../../DESIGN.md) |
| Re-analyze without re-running models | `analyze` / `report` / `build_site` | [rerun-analysis](../how-to/rerun-analysis.md) |

## Directory Layout

- `deseretbench/`: `runner.py` (backends, cache, per-backend provenance), `run_store.py` (model-partitioned additive store), `run_benchmark.py` (Phase 1 mc/open), `judge_run.py` (standalone Phase 2 primary or 3-lab panel), `score_mc.py`, `judge.py`, `stats.py`, `analyze.py`, `framing.py`, `report.py`, `build_site.py`, `build_onepager.py`, `v03_pipeline.py`, `schema.py`, `packs/` (call-time pluggable packs), `newpack.py`, `pitman/` (`spec.py`, `synth.py`, `decoder.py`, `eval.py`), and question authoring modules.
- `templates/`: Jinja2 templates (`_nav.html.j2`, `index.html.j2`, `data.html.j2`, `explorer.html.j2`, `pitman_index.html.j2`).
- `assets/site-data.js` & `pitman/pitman-spec.js`: generated JS artifacts (always regenerate via `build_site.py`).
- `configs/`: `models.yaml`, `run_config.yaml`.
- `data/`: question pools, `data/pitman/pitman_spec.json`, `data/site_interactive_data.json`.
- `runs/`, `cache/`, `reports/`, `results/`: run outputs, content-addressed cache, rendered reports, `provenance_manifest.json`.
- `scripts/`: `run_all.sh`, `resilient_run.sh`, `finish_pipeline.sh`.
- `tests/`: pytest behavioral contract.

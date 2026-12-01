# AGENTS.md: how to work in this repo

This codebase is yours: what it's for and how it's built are your call, and you'll keep building on it.

*For AI agents and human contributors alike. Opinionated on purpose. Each layer goes
one level deeper: read until you have what you need, then follow the links.*

## Layer 0: what this is

DeseretBench is a reproducible benchmark measuring Latter-day Saint doctrinal
accuracy, cultural fluency, and life-choice alignment in large language models,
plus PitmanBench for 1840s-1850s Pitman shorthand recognition.
The intent lives in [VISION.md](VISION.md). The normative technical spec is
[YELLOWPAPER.md](YELLOWPAPER.md). If those two disagree with anything else
(including this file), they win: VISION for *why*, YELLOWPAPER + code for *what*.

## Layer 1: canonical architecture ("One Thing For Everything") & prime rules

1. **ONE Pitman spec (`data/pitman/pitman_spec.json` -> `pitman/pitman-spec.js`):**
   `deseretbench/pitman/spec.py` loads `data/pitman/pitman_spec.json` and
   generates `pitman/pitman-spec.js` (`window.PITMAN_ENGINE`). Python synthesis,
   decoding, and browser trainer/explainer all derive from this single spec.
2. **Blind Zhang-Suen ink-skeleton evaluation (zero oracle coordinates):**
   `deseretbench/pitman/eval.py` and `deseretbench/pitman/decoder.py` score
   strokes blindly from rendered ink skeletons, never from ground-truth oracle
   coordinates.
3. **Additive model-partitioned run store + decoupled judging (`run_store.py` + `judge_run.py`):**
   Each `(model_id, phase)` writes into `<run_dir>/models/<safe_model_id>/` with
   typed per-backend provenance in `config_snapshot.json`, and atomically
   materializes composite JSONL views. Phase 2 judging runs via standalone
   `python -m deseretbench.judge_run` (single primary judge or 3-lab multi-judge
   panel). **Demolished: never re-introduce `merge_runs.py` or monolithic
   overwrite-all flat-file merges.**
4. **Canonical Jinja static site builder (`build_site.py` + `assets/site-data.js`):**
   `python -m deseretbench.build_site` renders `index.html`, `data.html`,
   `pitman/index.html`, `assets/site-data.js`, and `pitman/pitman-spec.js` from
   `templates/*.j2` and JSON data. Verify zero drift with
   `python -m deseretbench.build_site --check`. **Demolished: never hand-sync
   HTML tables or duplicate inline JS data blobs.**
5. **Call-time faith packs:** Pack resolution happens at call time via explicit
   arguments or `DESERETBENCH_PACK` / `run_config.yaml`, never frozen import-time
   globals.
6. **uv only.** `uv venv --python 3.12 .venv`, `uv pip install --python
   .venv/bin/python -e .`; dev tools via `uv pip install --python .venv/bin/python
   --group dev`. No pip-outside-uv, no poetry, no conda, no requirements.txt
   ([ADR-0008](docs/adr/0008-uv-only-python-toolchain.md)).
7. **Content-addressed call cache.** The `claude` CLI is the default measurement
   backend (cohorts may pin `ollama` or `openai_compat`). Every model call is
   cached in `./cache/` keyed on `{backend, model, system, prompt, effort, run_index}`
   ([ADR-0003](docs/adr/0003-content-addressed-response-cache.md)). Changing any
   keyed input re-buys calls; think before editing prompts or configs.
8. **Every published number is generated.** Leaderboard scores, CIs, p-values,
   and counts come from `analyze` -> `report` -> `build_site` / `build_onepager`.
   Never hand-edit a result; regenerate it.
9. **Treat AI-authored code as current state, not contract.** Trust order:
   tests > generated outputs > code > comments. Fix disagreements loudly with a test.
10. **Check for a live run before changing anything.**
    `pgrep -af "[f]inish_pipeline|[r]esilient_run"` - if active, do not edit
    `scripts/`, `configs/`, or `data/questions_*`, and do not launch a second run.
11. **Publishable hygiene.** Zero personal paths, Tailscale IPs, personal emails,
    or real names in committed files.
12. **Verification before commit:**
    ```bash
    .venv/bin/python -m pytest tests/ -q
    .venv/bin/python -m deseretbench.build_site --check
    ```

## Layer 2: task router

| If you want to... | Start at | Check against |
|---|---|---|
| Change MC scoring/extraction | `deseretbench/score_mc.py` | `tests/test_pipeline.py`, [YELLOWPAPER](YELLOWPAPER.md) |
| Run or change Phase 2 judging | `deseretbench/judge_run.py`, `deseretbench/judge.py` | [judge-design](docs/explanation/judge-design.md) |
| Change additive per-model storage | `deseretbench/run_store.py` | `tests/test_pipeline.py` |
| Change statistics | `deseretbench/stats.py`, `analyze.py` | `tests/test_stats.py`, [ADR-0006](docs/adr/0006-statistical-testing-protocol.md) |
| Add a model | `configs/models.yaml` | [how-to](docs/how-to/add-a-model.md), [ADR-0010](docs/adr/0010-cohort-selection-by-cli-probe.md) |
| Run a hosted model (OpenAI/Grok/DeepSeek/GLM/Kimi) | `backend: openai_compat` in `configs/models.yaml` | [run-any-model](docs/how-to/run-any-model.md) |
| Add a new tradition (Catholic, Orthodox, ...) | `python -m deseretbench.newpack <key>` -> `deseretbench/packs/<key>/pack.py` | [add-a-faith-pack](docs/how-to/add-a-faith-pack.md) |
| Add/revise questions | `author` -> `assemble` -> `validate_questions` -> `balance_positions` | [how-to](docs/how-to/add-questions.md) |
| Regenerate site / check drift | `python -m deseretbench.build_site [--check]` | `templates/*.j2`, `assets/site-data.js` |
| Work on PitmanBench / blind HTR eval | `data/pitman/pitman_spec.json`, `deseretbench/pitman/{spec,synth,decoder,eval}.py` | `tests/test_pitman.py`, `pitman/pitman-spec.js` |
| Measure framed vs neutral condition | `run_benchmark --condition framed`, `deseretbench/framing.py` | [ADR-0015](docs/adr/0015-framed-prompt-condition.md) |
| Run human review or second judge | `deseretbench/human_review.py`, `deseretbench/second_judge.py` | [DESIGN](DESIGN.md), [judge-design](docs/explanation/judge-design.md) |
| Re-analyze without re-running models | `analyze` / `report` / `build_site` | [rerun-analysis](docs/how-to/rerun-analysis.md) |
| Understand a past decision | [docs/adr/](docs/adr/) | `DESIGN.md` |

## Layer 3: map of the repo

```
deseretbench/
  runner.py             model-call layer: claude_cli/anthropic_api/ollama/openai_compat,
                        content-addressed cache, retries, per-backend provenance
  run_store.py          model-partitioned additive result store (<run_dir>/models/<id>/)
  run_benchmark.py      Phase 1 mc/open execution writing into run_store partitions
  judge_run.py          standalone Phase 2 open-ended judging (primary or 3-lab multi-panel)
  score_mc.py           MC letter-extraction rule cascade
  judge.py              judge parsing/aggregation (personas + prompt from active pack)
  stats.py              bootstrap/Holm/Clopper-Pearson/Krippendorff/seeding
  analyze.py            scores + stats -> <pack>/summary.json (neutral runs only)
  framing.py            framed run vs neutral run -> framing.json, FRAMING.md
  report.py             summary.json -> <pack>/RESULTS.md, leaderboard, figures
  build_site.py         canonical Jinja site generator -> index.html, data.html,
                        pitman/index.html, assets/site-data.js, pitman/pitman-spec.js
  build_onepager.py     self-contained HTML one-pager report
  v03_pipeline.py       v0.3 orchestration pipeline
  schema.py             item validation (call-time pack resolution)
  packs/                pluggable faith packs (packs/lds, packs/_template)
  newpack.py            scaffold an external faith pack
  pitman/               spec.py (reads data/pitman/pitman_spec.json -> pitman-spec.js),
                        synth.py, decoder.py, eval.py (blind Zhang-Suen skeleton eval)
  author.py/assemble.py/validate_questions.py/balance_positions.py
                        question authoring and balance pipeline
templates/              Jinja2 templates (_nav.html.j2, index/data/explorer/pitman_index)
assets/site-data.js     generated canonical JS data bundle (do not hand-edit)
pitman/                 PitmanBench web pages + generated pitman-spec.js
configs/                models.yaml (cohort + judges), run_config.yaml
data/                   published question pool, data/pitman/pitman_spec.json,
                        data/site_interactive_data.json
scripts/                run_all.sh, resilient_run.sh, finish_pipeline.sh
runs/ · cache/ · reports/ · results/   outputs, cache, rendered reports, provenance_manifest.json
docs/                   Diataxis docs + ADRs (start at docs/README.md)
tests/                  pytest suite (behavioral contract)
```

## Layer 4: going deeper

- [docs/README.md](docs/README.md): the Diataxis router (tutorials / how-to /
  reference / explanation).
- [YELLOWPAPER.md](YELLOWPAPER.md): precise spec (cache-key tuple, served-model
  rules, extraction cascade, statistical formulas, record schemas).
- [PAPER.md](PAPER.md): white paper (motivation, method, results).
- [DESIGN.md](DESIGN.md): narrative design history; superseded details are marked.
- [RELATED_WORK.md](RELATED_WORK.md): the faith-AI evaluation landscape.

## Conventions

- Commits: imperative mood, small, scoped; explain *why* in the body when it isn't
  obvious. No AI attribution lines. Always set `GIT_AUTHOR_DATE` and
  `GIT_COMMITTER_DATE` to `YYYY-MM-01T00:00:00Z` (midnight UTC on the 1st of the
  month) so no local timezone or working-hour metadata enters git history; fold
  public pushes into clean monthly commits.
- Data/licensing: code MIT, data CC BY-NC-SA 4.0; keep the boundary clean
  ([ADR-0009](docs/adr/0009-dual-licensing-mit-cc-by-nc-sa.md)).
- Generated artifacts (`reports/`, `results/`, `runs/*`, `assets/site-data.js`,
  `pitman/pitman-spec.js`, rendered HTML) are outputs: regenerate via
  `build_site.py`, never hand-edit.
- This file (`AGENTS.md`) is the committed, vendor-neutral agent guide. Keep
  personal or machine-specific notes out of version control.

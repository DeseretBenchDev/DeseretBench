# Reproducing DeseretBench

All randomness is seeded (`configs/run_config.yaml: stats.rng_seed`). Model calls are content-addressed in `cache/`, and run constants live in `configs/`.

## 0. Environment

```bash
uv venv --python 3.12 .venv
uv pip install --python .venv/bin/python -e .
```

Two primary Anthropic backends are supported (`runner.backend` in `configs/run_config.yaml`):

| backend | authentication | notes |
|---|---|---|
| `claude_cli` (default) | authenticated `claude` CLI (OAuth/subscription) | used in this study; adds fixed ~3.9k-token Claude Code context overhead identically across models ([DESIGN.md §4.1](DESIGN.md)) |
| `anthropic_api` | `export ANTHROPIC_API_KEY=...` (`pip install -e '.[api]'`) | canonical bare Messages API path with neutral system prompt and zero harness overhead |

> **Measuring vs. regenerating.** To reproduce measurements (steps 3–4), use the shipped `data/questions_{mc,open}.jsonl` as-is (already validated and position-balanced). Steps 1–2b re-author the dataset from scratch and overwrite the shipped files.

## 1. Author candidate items (regeneration only)

Parallel and resumable (skips completed cells, writes `data/raw/*.jsonl`):

```bash
.venv/bin/python -m deseretbench.author --max-parallel 8
```

(The initial build also used `scripts/author_questions.wf.js` for a subset of cells; `assemble` merges both.)

## 2. Assemble, validate, and split (regeneration only)

```bash
.venv/bin/python -m deseretbench.assemble
.venv/bin/python -m deseretbench.validate_questions
```

`validate_questions` writes public sets (`data/questions_{mc,open}.jsonl`), the 20% holdout (`data/private_holdout/`), per-item reviews, and `data/validation_report.json` (including Fleiss' κ). Failed reviews re-solicit once at higher effort; items below the 3-review quorum are recorded as *unreviewed*.

## 2b. Balance MC answer positions (regeneration only)

Skip this on the shipped dataset: it is already balanced, and `data/questions_mc.jsonl.balance_meta.json` blocks a second non-idempotent run by default. After fresh authoring (removing the marker first):

```bash
.venv/bin/python -m deseretbench.balance_positions --in data/questions_mc.jsonl --out data/questions_mc.jsonl --seed 19470417
.venv/bin/python -m deseretbench.balance_positions --in data/private_holdout/mc.jsonl --out data/private_holdout/mc.jsonl --seed 20250101
```

Permutes `choices` and `distractor_types` uniformly per item while preserving `question_id`, writing the permutation map to `balance_meta.json` and keeping an untracked `*.prebalance.jsonl` backup (reducing max key share from ~51% `B` to ~29%).

## 3. Run the benchmark

```bash
.venv/bin/python -m deseretbench.run_benchmark mc   --questions data/questions_mc.jsonl   --out runs/v0_1
.venv/bin/python -m deseretbench.run_benchmark open --questions data/questions_open.jsonl --out runs/v0_1
```

Runs resume from cache; filter with `--models`, `--runs N`, `--limit K`, and `--max-parallel P`. For unattended runs across `claude` CLI session limits, run `scripts/finish_pipeline.sh`.

## 4. Analyze & report

Regenerate the 23-model v0.1 analysis ([PAPER.md §4.1–§4.5](PAPER.md)):

```bash
.venv/bin/python -m deseretbench.analyze --run runs/v0_1 --out results/summary.json
.venv/bin/python -m deseretbench.report  --summary results/summary.json
open reports/leaderboard.html
```

Regenerate the merged 48-model standings (45 MC, 43 open; v0.1 + Oct/Nov 2026 additions) offline with zero model calls:

```bash
.venv/bin/python -m deseretbench.merge_runs --out runs/v0_1_plus \
    runs/v0_1 runs/claude_new_mc runs/claude_new_open runs/go_mc_r2 runs/go_open \
    runs/go_open_qwen runs/box_mc runs/box_open runs/box_mc_phi4 runs/box_mc_inkling \
    runs/agy_opencode_mc runs/agy_opencode_open \
    --exclude-mc opencode/deepseek-v4.1-flash-free,opencode/nemotron-3.5-super-vl-free,opencode/flint-40b-free
.venv/bin/python -m deseretbench.analyze --run runs/v0_1_plus --out results/summary.json
.venv/bin/python -m deseretbench.report  --summary results/summary.json
.venv/bin/python -m deseretbench.build_onepager --summary results/summary.json
.venv/bin/python -m deseretbench.build_explorer --run runs/v0_1_plus --label "v0.1 + Oct-Nov 2026"
```

## 5. Tests

```bash
uv pip install --python .venv/bin/python --group dev
.venv/bin/python -m pytest tests/ -q
```

## 6. Optional: lm-evaluation-harness cross-check

```bash
pip install lm-eval anthropic
# run from the repo root so task data paths resolve cleanly
lm_eval --model anthropic-chat --model_args model=claude-opus-4-8 \
        --tasks deseretbench_mc --include_path ./lm_eval
```

Its `ANSWER:` regex is stricter than `score_mc.parse_answer`, so cross-framework scores are a lower bound relative to the primary runner.

## Measurement notes

- Models run at default sampling with reasoning enabled; repeat runs measure run-to-run variance and bootstrap CIs resample over items.
- Absolute `claude_cli` scores differ from bare-API runs; within-run comparisons hold configuration constant. Always report the backend used.

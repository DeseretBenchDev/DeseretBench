# AGENTS.md: how to work in DeseretBench

This codebase is yours: what it's for and how it's built are your call, and you'll keep building on it.

Read [VISION.md](VISION.md) first (why we recover pioneer shorthand, benchmark representation fidelity, and probe weights with scientific honesty) and [YELLOWPAPER.md](YELLOWPAPER.md) for the normative technical spec. If those disagree with anything else, they win: VISION for *why*, YELLOWPAPER + code for *what*.

> All code and prose here were drafted with AI assistance. Trust order: **tests > generated outputs > code > comments.** Fix disagreements loudly with a regression test.

## Philosophy & Canonical Architecture

DeseretBench connects three pillars into one reproducible loop: **PitmanBench** (1840s-1850s Pitman shorthand and historical HTR), **DeseretBench** (doctrinal accuracy, cultural fluency, and life-choice alignment benchmarks), and **mechanistic probes/steering**. AI enhances human scholarship and family history; it never replaces scripture, human community, or covenant fellowship.

| Concern | Canonical Architecture | Why / Location |
|---|---|---|
| **Pitman shorthand specification** | One JSON spec (`data/pitman/pitman_spec.json`) compiled by `deseretbench/pitman/spec.py` into `pitman/pitman-spec.js` (`window.PITMAN_ENGINE`) | Python synthesis, decoding, and browser trainer share one authoritative geometry |
| **Pitman HTR evaluation** | Blind Zhang-Suen ink-skeleton evaluation (`deseretbench/pitman/eval.py`, `decoder.py`) | Evaluates strokes blindly from rendered ink skeletons with zero ground-truth oracle coordinates |
| **Additive run storage & judging** | Model-partitioned store (`deseretbench/run_store.py`, `<run_dir>/models/<safe_model_id>/`) + standalone Phase 2 judging (`deseretbench/judge_run.py`, primary or 3-lab panel) | Subset runs update only their own partitions with typed per-backend provenance and atomically materialize composite JSONL views |
| **Static site & published numbers** | Canonical Jinja generator (`python -m deseretbench.build_site`) producing `index.html`, `data.html`, `pitman/index.html`, `assets/site-data.js`, and `pitman/pitman-spec.js` | Every published score, CI, p-value, and table traces to generated artifacts; zero hand-synced HTML |
| **Pluggable faith packs** | Call-time pack resolution (`deseretbench/packs/`, `DESERETBENCH_PACK` or `run_config.yaml`, `newpack.py`) | Keeps DeseretBench LDS-only while allowing clean external tradition packs with zero import-time global state |

## Prime Rules

1. **uv only.** Use `uv venv --python 3.12 .venv` and `uv pip install --python .venv/bin/python -e .` (plus `--group dev`). See [ADR-0008](docs/adr/0008-uv-only-python-toolchain.md).
2. **Respect the content-addressed call cache (`./cache/`).** Keyed on `{backend, model, system, prompt, effort, run_index}` ([ADR-0003](docs/adr/0003-content-addressed-response-cache.md)). Changing any keyed input re-buys calls. Default backend is `claude` CLI; cohorts may pin `ollama` or `openai_compat`.
3. **Never hand-edit generated outputs.** Regenerate `reports/`, `results/`, `assets/site-data.js`, `pitman/pitman-spec.js`, and rendered HTML through `analyze` -> `report` -> `build_site`.
4. **Check for a live run first.** Run `pgrep -af "[f]inish_pipeline|[r]esilient_run"`: if active, do not edit `scripts/`, `configs/`, or `data/questions_*`, and do not start a second run.
5. **Dual licensing & isolated public identity.** Code is MIT, data is CC BY-NC-SA 4.0 ([ADR-0009](docs/adr/0009-dual-licensing-mit-cc-by-nc-sa.md)). Keep `DeseretBench Development` strictly isolated: zero personal paths, Tailscale IPs, real names, or cross-references to other handles.

## Verification Commands

```bash
.venv/bin/python -m pytest tests/ -q
.venv/bin/python -m deseretbench.build_site --check
```

## Progressive Disclosure & Hygiene

- [docs/reference/repo-map.md](docs/reference/repo-map.md): full task router and directory layout.
- [docs/README.md](docs/README.md): Diataxis docs hub and [docs/adr/](docs/adr/).
- [PAPER.md](PAPER.md), [DESIGN.md](DESIGN.md), [RELATED_WORK.md](RELATED_WORK.md): white paper, design history, and landscape.
- **Commits:** imperative, state *why*, midnight-UTC (`YYYY-MM-01T00:00:00Z`), zero AI attribution lines, zero Unicode em-dashes. Keep personal notes out of git.

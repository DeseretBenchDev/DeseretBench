# Contributing to DeseretBench

DeseretBench benchmarks LLM competence inside The Church of Jesus Christ of Latter-day Saints on top of a tradition-agnostic evaluation harness. Contributions are welcome from domain experts and engineers alike.

## Ways to contribute

- **Fix items:** open an issue or PR for any wrong answer key or weak distractor. Domain review is the highest-leverage work.
- **Build a pack for another tradition:** scaffold a standalone benchmark using the shared harness (below).
- **Add models:** see [docs/how-to/add-a-model.md](docs/how-to/add-a-model.md) (local Ollama and Claude) or [docs/how-to/run-any-model.md](docs/how-to/run-any-model.md) (OpenAI-compatible endpoints).
- **Improve code and docs:** PRs with tests are welcome.

## Add another tradition (faith pack)

DeseretBench stays LDS-only; other traditions live as standalone packs outside the core package:

```bash
python -m deseretbench.newpack catholic --name "the Catholic tradition"
```

This scaffolds gitignored `packs/catholic/` with reusable structure and `TODO` markers. Fill in the pack definition and grounding brief, then run the authoring and scoring pipeline. See [docs/how-to/add-a-faith-pack.md](docs/how-to/add-a-faith-pack.md) and `deseretbench/packs/lds/pack.py` as the reference implementation.

Key every answer to the tradition's mainstream official position and write minority or outside positions accurately as distractors.

## Development setup

```bash
uv venv --python 3.12 .venv
uv pip install --python .venv/bin/python -e .
.venv/bin/python -m pytest
```

No external services or API keys are required to run the test suite.

## Conventions

- **Tests first:** pair behavioral changes with failing-then-passing tests and keep `pytest` green.
- **Generated statistics only:** every number in docs and reports derives from `results/summary.json`. Update data or code and regenerate instead of hand-editing numbers.
- **Focused commits:** keep commits scoped and explain *why* in the message.
- **Protect the LDS reference set:** non-LDS packs namespace into `data/<key>/`, `results/<key>/`, and `reports/<key>/`. Shared-code PRs must leave `reports/RESULTS.md` byte-identical on the LDS run.
- **License:** code ships under MIT (`LICENSE`); question data ships under CC BY-NC-SA 4.0 (`LICENSE-DATA`).

Start with [AGENTS.md](AGENTS.md) for the repo map, [DESIGN.md](DESIGN.md) for methodology, and [docs/README.md](docs/README.md) for guides.

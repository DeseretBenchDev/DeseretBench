"""Architecture invariants promoted from prose to executable pytest checks."""

from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent


def test_agents_md_stays_compact_and_clean() -> None:
    agents = REPO_ROOT / "AGENTS.md"
    assert agents.is_file(), "AGENTS.md must exist at repo root."
    raw = agents.read_bytes()
    assert len(raw) <= 8192, (
        f"AGENTS.md is {len(raw)} bytes (cap 8192). "
        "Move detailed tables into docs/reference/ behind a 1-line link."
    )
    text = raw.decode("utf-8")
    assert "\u2014" not in text, (
        "AGENTS.md contains Unicode em-dash U+2014; use plain punctuation instead."
    )


def test_additive_run_store_replaces_merge_runs() -> None:
    assert not (REPO_ROOT / "deseretbench" / "merge_runs.py").exists(), (
        "deseretbench/merge_runs.py must not exist: per-model runs use the additive "
        "model-partitioned deseretbench/run_store.py and standalone deseretbench/judge_run.py."
    )
    assert (REPO_ROOT / "deseretbench" / "run_store.py").is_file()
    assert (REPO_ROOT / "deseretbench" / "judge_run.py").is_file()


def test_canonical_pitman_spec_and_site_builder_present() -> None:
    for rel in (
        "data/pitman/pitman_spec.json",
        "pitman/pitman-spec.js",
        "deseretbench/build_site.py",
        "assets/site-data.js",
    ):
        assert (REPO_ROOT / rel).is_file(), f"Missing canonical artifact: {rel}"

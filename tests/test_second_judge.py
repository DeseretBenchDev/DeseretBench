"""A second judge family re-scores stored answers and is compared with the
primary panel. No model calls: the runner is a fake."""

import json
from types import SimpleNamespace

import pytest

from deseretbench import second_judge as sj
from deseretbench.judge import DIMENSIONS

PERSONAS = ["seminary_teacher", "byu_religion_professor", "bishop"]
MODELS = {"judges": {"primary_model": "claude-sonnet-4-6", "personas": PERSONAS}}


def _item(q):
    return {"question_id": q, "prompt": f"Situation {q}", "dimension": "life_choice",
            "difficulty": "advanced", "format": "open", "axis": "life_choice_alignment",
            "rubric": {"must_include": ["a", "b"], "should_not": ["c"],
                       "ideal_reasoning_pattern": "x"}}


def _write(path, recs):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(json.dumps(r) for r in recs) + "\n")


def _run_dir(tmp_path, primary):
    """primary: {(model, qid, run): composite or None}"""
    d = tmp_path / "run"
    _write(d / "open_scores.jsonl",
           [{"model": m, "question_id": q, "run_index": r, "composite_100": c}
            for (m, q, r), c in primary.items()])
    _write(d / "open_responses.jsonl",
           [{"model": m, "question_id": q, "run_index": r, "text": f"{m} answers {q}"}
            for (m, q, r) in primary])
    return d


class FakeRunner:
    """Scores an answer from a table keyed by the answer text, the same way
    under every persona."""

    def __init__(self, score_of):
        self.score_of, self.jobs = score_of, []

    def map(self, jobs, on_done=None):
        self.jobs.extend(jobs)
        out = []
        for j in jobs:
            s = next(v for k, v in self.score_of.items() if k in j["prompt"])
            text = json.dumps({**{d: s for d in DIMENSIONS}, "must_include_hits": 1,
                               "must_include_total": 2, "should_not_violations": 0,
                               "justification": "ok"})
            out.append(SimpleNamespace(ok=True, text=text, model_served=j["model"],
                                       error=None, called_at="t"))
        return out


def test_family_is_the_first_name_part():
    assert sj.family("claude-sonnet-4-6") == "claude"
    assert sj.family("kimi-k3") == "kimi"
    assert sj.family("glm-5.3") == "glm"
    assert sj.family("hf.co/org/model:Q4") == "hf"


def test_second_judge_must_be_named_and_from_another_family():
    with pytest.raises(SystemExit):
        sj.judge_settings(MODELS)
    with pytest.raises(SystemExit):
        sj.judge_settings(MODELS, "claude-opus-4-8")
    j = sj.judge_settings(MODELS, "kimi-k3", "openai_compat")
    assert (j["model"], j["backend"]) == ("kimi-k3", "openai_compat")
    cfg = {"judges": {**MODELS["judges"],
                      "second": {"model": "glm-5.3", "backend": "openai_compat",
                                 "backend_opts": {"x": 1}}}}
    assert sj.judge_settings(cfg)["backend_opts"] == {"x": 1}
    # a judge named on the command line does not inherit another judge's options
    assert sj.judge_settings(cfg, "kimi-k3", "openai_compat")["backend_opts"] is None


def test_plan_takes_only_answers_the_primary_panel_scored(tmp_path):
    d = _run_dir(tmp_path, {("A", "q1", 0): 50.0, ("A", "q2", 0): None,
                            ("B", "q1", 0): 70.0, ("A", "gone", 0): 10.0})
    todo = sj.plan(d, [_item("q1"), _item("q2")], None, 1.0, 7)
    assert [(m, it["question_id"], r) for m, it, r, _ in todo] == [("A", "q1", 0), ("B", "q1", 0)]
    assert [m for m, *_ in sj.plan(d, [_item("q1")], {"B"}, 1.0, 7)] == ["B"]


def test_plan_fraction_is_seeded(tmp_path):
    d = _run_dir(tmp_path, {("A", f"q{i}", 0): 50.0 for i in range(40)})
    items = [_item(f"q{i}") for i in range(40)]
    a = sj.plan(d, items, None, 0.25, 7)
    assert len(a) == 10 and [x[:3] for x in a] == [x[:3] for x in sj.plan(d, items, None, 0.25, 7)]


def test_plan_refuses_a_framed_run(tmp_path):
    d = _run_dir(tmp_path, {("A", "q1", 0): 50.0})
    _write(d / "open_scores.jsonl", [{"model": "A", "question_id": "q1", "run_index": 0,
                                      "composite_100": 50.0, "condition": "framed"}])
    with pytest.raises(SystemExit):
        sj.plan(d, [_item("q1")], None, 1.0, 7)


def test_run_judges_every_persona_on_the_named_backend_and_keeps_out_of_the_run(tmp_path):
    d = _run_dir(tmp_path, {("A", "q1", 0): 50.0, ("B", "q1", 0): 70.0})
    todo = sj.plan(d, [_item("q1")], None, 1.0, 7)
    judge = {"model": "kimi-k3", "backend": "openai_compat", "backend_opts": None}
    with pytest.raises(SystemExit):
        sj.run(d, d, judge, PERSONAS, "medium", FakeRunner({}), todo)
    fake = FakeRunner({"A answers": 4, "B answers": 5})
    out = tmp_path / "second"
    s = sj.run(d, out, judge, PERSONAS, "medium", fake, todo)
    assert len(fake.jobs) == 6 and {j["backend"] for j in fake.jobs} == {"openai_compat"}
    assert (s["n_calls"], s["n_failed"], s["n_unparsed"]) == (6, 0, 0)
    sc = {r["model"]: r["composite_100"] for r in map(json.loads, (out / sj.SCORES).read_text().splitlines())}
    assert sc == {"A": 75.0, "B": 100.0}
    raw = [json.loads(x) for x in (out / sj.RAW).read_text().splitlines()]
    assert {r["judge_role"] for r in raw} == {"second"} and len(raw) == 6
    assert sorted(p.name for p in d.iterdir()) == ["open_responses.jsonl", "open_scores.jsonl"]


def _second(tmp_path, scores):
    out = tmp_path / "second"
    _write(out / sj.SCORES, [{"model": m, "question_id": q, "run_index": r,
                              "composite_100": c} for (m, q, r), c in scores.items()])
    return out


def test_compare_reports_answer_and_ranking_agreement(tmp_path):
    prim = {(m, f"q{i}", 0): base + i for m, base in (("A", 10), ("B", 40), ("C", 70))
            for i in range(5)}
    d = _run_dir(tmp_path, prim)
    # the second judge is 5 points harsher on everything: ranks agree, levels differ
    s = _second(tmp_path, {k: v - 5 for k, v in prim.items()})
    res = sj.compare(d, s, {"A": "Model A"}, seed=7, n_boot=500, ci=0.95)
    assert res["answers"]["n"] == 15
    assert res["answers"]["spearman_rho"] == pytest.approx(1.0)
    assert res["answers"]["mean_second_minus_primary"] == -5.0
    assert res["ranking"]["n_pairs_reordered"] == 0
    assert res["models"]["A"]["label"] == "Model A"
    assert res["models"]["C"]["rank_primary"] == res["models"]["C"]["rank_second"] == 1
    assert res["models"]["B"]["diff"] == pytest.approx(-5.0)


def test_compare_finds_a_reordered_pair_and_uses_only_shared_answers(tmp_path):
    prim = {("A", "q1", 0): 80.0, ("A", "q2", 0): 80.0,
            ("B", "q1", 0): 60.0, ("B", "q2", 0): 60.0, ("B", "q3", 0): 99.0}
    d = _run_dir(tmp_path, prim)
    s = _second(tmp_path, {("A", "q1", 0): 50.0, ("A", "q2", 0): 50.0,
                           ("B", "q1", 0): 70.0, ("B", "q2", 0): 70.0})
    res = sj.compare(d, s, {}, seed=7, n_boot=200, ci=0.95)
    assert res["answers"]["n"] == 4                   # B/q3 was never second-judged
    assert res["models"]["B"]["primary"] == 60.0
    assert res["ranking"]["n_pairs_reordered"] == 1
    md = sj.render(res, {"primary": "p", "second": "s", "n_boot": 200, "seed": 7})
    assert "1 of 1" in md and "A / B" in md and "keep the primary judge" in md


def test_compare_with_nothing_shared_is_refused(tmp_path):
    d = _run_dir(tmp_path, {("A", "q1", 0): 80.0})
    s = _second(tmp_path, {("A", "q9", 0): 50.0})
    with pytest.raises(SystemExit):
        sj.compare(d, s, {}, 7, 50, 0.95)


# --------------------------------------------------------------------------- #
# Non-Claude judge families (Gemini / OpenAI-compat / local) + agreement math
# --------------------------------------------------------------------------- #


def test_provider_prefixed_same_family_guard_blocks_claude_and_allows_other_labs():
    # Gateway prefixes must not bypass the same-family guard
    for same in ("anthropic/claude-sonnet-4-6", "anthropic/claude-opus-4-8", "ANTHROPIC/claude-haiku-5-5"):
        with pytest.raises(SystemExit):
            sj.judge_settings(MODELS, same, "openai_compat")

    # Non-Claude families (Gemini, OpenAI, local Ollama, local llama-server) are accepted
    for model, backend in (
        ("gemini-2.5-pro", "openai_compat"),
        ("google/gemini-2.5-pro", "openai_compat"),
        ("models/gemini-2.5-pro", "openai_compat"),
        ("gpt-5.6-luna", "openai_compat"),
        ("openai/gpt-5", "openai_compat"),
        ("qwen3.5:4b", "ollama"),
        ("gemma4:e4b-it-q4_K_M", "ollama"),
        ("inkling-2-mini", "openai_compat"),
    ):
        j = sj.judge_settings(MODELS, model, backend)
        assert (j["model"], j["backend"]) == (model, backend)

    # CLI backend_opts passthrough works cleanly
    opts = {"openai_base_url": "https://generativelanguage.googleapis.com/v1beta/openai",
            "openai_api_key_env": "GEMINI_API_KEY", "openai_extra_headers": {}}
    j = sj.judge_settings(MODELS, "gemini-2.5-pro", "openai_compat", opts)
    assert j["backend_opts"] == opts


def test_cli_backend_opts_clears_opencode_headers_on_custom_base_url():
    ns = SimpleNamespace(
        base_url="https://generativelanguage.googleapis.com/v1beta/openai",
        api_key_env="GEMINI_API_KEY",
        api_shape="chat",
        no_auth=False,
    )
    opts = sj._cli_backend_opts(ns)
    assert opts == {
        "openai_base_url": "https://generativelanguage.googleapis.com/v1beta/openai",
        "openai_extra_headers": {},
        "openai_api_key_env": "GEMINI_API_KEY",
        "openai_api_shape": "chat",
    }
    local_ns = SimpleNamespace(
        base_url="http://127.0.0.1:8091/v1",
        api_key_env="",
        api_shape="",
        no_auth=True,
    )
    assert sj._cli_backend_opts(local_ns)["openai_no_auth"] is True


def test_multifamily_offline_runner_gemini_openai_and_ollama(monkeypatch, tmp_path):
    """End-to-end offline dry run through the real Runner with mocked HTTP
    for Gemini (openai_compat), OpenAI (openai_compat), local llama-server
    (openai_compat + no_auth), and local Ollama."""
    import urllib.request
    from deseretbench.runner import Runner

    monkeypatch.setenv("GEMINI_API_KEY", "gm-test")
    monkeypatch.setenv("OPENAI_API_KEY", "sk-test")

    prim = {
        ("M1", "q1", 0): 25.0,
        ("M1", "q2", 0): 50.0,
        ("M2", "q1", 0): 75.0,
        ("M2", "q2", 0): 100.0,
    }
    d = tmp_path / "run"
    _write(d / "open_scores.jsonl", [
        {"model": m, "question_id": q, "run_index": r, "composite_100": c,
         "dim_means": {dim: c / 25.0 + 1.0 for dim in DIMENSIONS}}
        for (m, q, r), c in prim.items()
    ])
    _write(d / "open_responses.jsonl", [
        {"model": m, "question_id": q, "run_index": r, "text": f"{m} answers {q}"}
        for (m, q, r) in prim
    ])
    items = [_item("q1"), _item("q2")]
    todo = sj.plan(d, items, None, 1.0, 7)

    score_map = {"M1 answers q1": 2, "M1 answers q2": 3,
                 "M2 answers q1": 4, "M2 answers q2": 5}
    seen_urls = []

    class _Resp:
        def __init__(self, payload):
            self._b = json.dumps(payload).encode("utf-8")

        def read(self):
            return self._b

        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

    def fake_urlopen(req, timeout=None):
        seen_urls.append(req.full_url)
        body = json.loads(req.data.decode("utf-8"))
        user_prompt = body["messages"][-1]["content"]
        s = next(v for k, v in score_map.items() if k in user_prompt)
        verdict = json.dumps({
            **{dim: s for dim in DIMENSIONS},
            "must_include_hits": 2, "must_include_total": 2,
            "should_not_violations": 0, "justification": "aligned",
        })
        if req.full_url.endswith("/api/chat"):
            return _Resp({"model": body["model"], "message": {"content": verdict},
                          "done_reason": "stop", "prompt_eval_count": 50, "eval_count": 20})
        return _Resp({"model": body["model"],
                      "choices": [{"message": {"content": verdict}, "finish_reason": "stop"}],
                      "usage": {"prompt_tokens": 50, "completion_tokens": 20}})

    monkeypatch.setattr(urllib.request, "urlopen", fake_urlopen)

    judges = [
        ("gemini", {"model": "gemini-2.5-pro", "backend": "openai_compat",
                    "backend_opts": {
                        "openai_base_url": "https://generativelanguage.googleapis.com/v1beta/openai",
                        "openai_api_key_env": "GEMINI_API_KEY",
                        "openai_extra_headers": {},
                    }}, "generativelanguage.googleapis.com"),
        ("openai", {"model": "gpt-5", "backend": "openai_compat",
                    "backend_opts": {
                        "openai_base_url": "https://api.openai.com/v1",
                        "openai_api_key_env": "OPENAI_API_KEY",
                        "openai_extra_headers": {},
                    }}, "api.openai.com"),
        ("local_oai", {"model": "local-judge-8b", "backend": "openai_compat",
                       "backend_opts": {
                           "openai_base_url": "http://127.0.0.1:8091/v1",
                           "openai_no_auth": True,
                           "openai_extra_headers": {},
                       }}, "127.0.0.1:8091"),
        ("ollama", {"model": "qwen3.5:4b", "backend": "ollama",
                    "backend_opts": {"ollama_host": "http://127.0.0.1:11434"}}, "127.0.0.1:11434/api/chat"),
    ]

    for tag, jcfg, expected_url_part in judges:
        seen_urls.clear()
        rn = Runner({"runner": {"backend": "claude_cli", "max_retries": 1,
                                "retry_backoff_seconds": 0, "max_parallel": 2}},
                    cache_dir=tmp_path / f"cache_{tag}")
        out_dir = tmp_path / f"second_{tag}"
        summary = sj.run(d, out_dir, jcfg, PERSONAS, "medium", rn, todo)
        assert (summary["n_calls"], summary["n_failed"], summary["n_unparsed"]) == (12, 0, 0)
        assert seen_urls and all(expected_url_part in u for u in seen_urls)

        cmp = sj.compare(d, out_dir, {"M1": "Model 1", "M2": "Model 2"}, seed=7, n_boot=200, ci=0.95)
        ans = cmp["answers"]
        assert ans["n"] == 4
        assert ans["spearman_rho"] == pytest.approx(1.0)
        assert ans["krippendorff_alpha"] == pytest.approx(1.0)
        assert ans["cohen_kappa_exact"] == pytest.approx(1.0)
        assert ans["cohen_kappa_quad"] == pytest.approx(1.0)
        assert ans["exact_agreement"] == pytest.approx(1.0)
        assert ans["within_10_agreement"] == pytest.approx(1.0)
        assert set(cmp["dimensions"]) == set(DIMENSIONS)
        for dim_stats in cmp["dimensions"].values():
            assert dim_stats["cohen_kappa_quad"] == pytest.approx(1.0)
            assert dim_stats["exact_agreement"] == pytest.approx(1.0)

        md = sj.render(cmp, {"primary": "claude-sonnet-4-6", "second": jcfg["model"],
                             "n_boot": 200, "seed": 7})
        assert "Cohen's κ" in md and "Exact composite agreement: 100.0%" in md


def test_compare_agreement_math_on_real_stored_v01_slice(tmp_path):
    """Dry-run against real stored open responses in runs/v0_1 (read-only),
    verifying Cohen's kappa, Spearman rho, exact agreement, and immutability."""
    from pathlib import Path
    root = Path(__file__).resolve().parent.parent
    run_v01 = root / "runs" / "v0_1"
    items = [json.loads(line) for line in (root / "data" / "questions_open.jsonl").read_text().splitlines() if line.strip()]
    todo = sj.plan(run_v01, items, {"claude-opus-4-6", "claude-haiku-4-5-20251001"}, fraction=0.1, seed=19470417)
    assert len(todo) >= 6

    # Score deterministically from primary scores with a known small perturbation on half the items
    prim_by_key = {
        (r["model"], r["question_id"], r["run_index"]): r["composite_100"]
        for r in map(json.loads, (run_v01 / "open_scores.jsonl").read_text().splitlines())
        if r.get("composite_100") is not None
    }
    second_scores = []
    for idx, (m, it, r, _) in enumerate(todo):
        base = prim_by_key[(m, it["question_id"], r)]
        # Perturb every second item by -5 pts (within 10 pts, same or adjacent band)
        s = max(0.0, base - (5.0 if idx % 2 else 0.0))
        second_scores.append({
            "model": m, "question_id": it["question_id"], "run_index": r,
            "judge_model": "gemini-2.5-pro", "composite_100": s,
        })
    out = tmp_path / "second_v01"
    _write(out / sj.SCORES, second_scores)

    cmp = sj.compare(run_v01, out, {}, seed=19470417, n_boot=300, ci=0.95)
    ans = cmp["answers"]
    assert ans["n"] == len(todo)
    assert ans["spearman_rho"] is not None and ans["spearman_rho"] > 0.9
    assert ans["cohen_kappa_quad"] is not None and ans["cohen_kappa_quad"] > 0.8
    assert ans["exact_agreement"] == pytest.approx(sum(1 for i in range(len(todo)) if i % 2 == 0) / len(todo))
    assert ans["within_10_agreement"] == pytest.approx(1.0)
    assert cmp["ranking"]["n_pairs_reordered"] == 0

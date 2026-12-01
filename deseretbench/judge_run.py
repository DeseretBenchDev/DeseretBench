"""Standalone Phase 2 open-ended judging stage for DeseretBench.

Decouples judging from generation and natively executes either:
  * the single primary judge (`models.yaml: judges.primary_model`), with
    optional `--judge-crosscheck`, OR
  * the M10 3-lab multi-judge panel (`models.yaml: judges.multi_panel`) via
    `judge.load_multi_judge_config` and `judge.average_multi_judge_panels`.

Usage:
  python -m deseretbench.judge_run --run runs/v0_3 --questions data/questions_open.jsonl [--multi-panel]
"""

from __future__ import annotations

import argparse
import threading
from collections import defaultdict
from pathlib import Path
from typing import Any, Sequence

import yaml

from . import judge as judgemod
from .packs import Pack, active_pack
from .run_store import update_model_provenance, write_phase_records
from .runner import Runner
from .schema import load_jsonl

ROOT = Path(__file__).resolve().parent.parent


def _condition_fields(condition: str) -> dict:
    return {} if condition == "neutral" else {"condition": condition}


def _concise_fields(text: str, concise_cap: int) -> dict:
    if concise_cap <= 0:
        return {}
    return judgemod.check_concise_cap(text, concise_cap)


def _pick_crosscheck_keys(keys: list, fraction: float, seed: int) -> list:
    import random
    n = round(len(keys) * fraction)
    rng = random.Random(seed)
    return sorted(rng.sample(sorted(keys), n))


def judge_open_responses(
    *,
    run_dir: Path,
    items: Sequence[dict],
    responses: Sequence[dict],
    run_cfg: dict,
    models_cfg: dict,
    runner: Runner,
    cohort: Sequence[dict],
    condition: str = "neutral",
    concise_cap: int = 0,
    multi_panel: bool = False,
    judge_crosscheck: bool = False,
    replace: bool = False,
    pack: Pack | None = None,
) -> dict[str, Any]:
    """Judge generated open-ended responses and write `open_judge_raw.jsonl` +
    `open_scores.jsonl` into the model-partitioned run store."""
    p = pack or active_pack()
    jcfg = models_cfg["judges"]
    personas = list(jcfg["personas"])
    jeffort = run_cfg["effort"].get("judge", "medium")
    judge_system = p.judge_system

    items_by_id = {it["question_id"]: it for it in items}
    cohort_by_id = {m["id"]: m for m in cohort}

    # Build (model_meta, item, run_index, text) tuples for non-empty responses
    valid_responses: list[tuple[dict, dict, int, str]] = []
    for rec in responses:
        text = rec.get("text") or ""
        if not text or not rec.get("call_ok", True):
            continue
        it = items_by_id.get(rec["question_id"])
        if it is None:
            continue
        mid = rec["model"]
        m_meta = cohort_by_id.get(mid) or {
            "id": mid,
            "tier": rec.get("tier", "unknown"),
            "label": rec.get("label", mid),
        }
        valid_responses.append((m_meta, it, int(rec["run_index"]), text))

    raw_records: list[dict] = []
    score_records: list[dict] = []
    n_parse_failed = 0

    if multi_panel:
        panel_specs = judgemod.load_multi_judge_config(models_cfg, require_distinct_labs=True)
        jjobs, jmetas = [], []
        for m, it, r, text in valid_responses:
            for spec in panel_specs:
                for persona in personas:
                    jp = judgemod.build_judge_prompt(it, text, persona, pack=p)
                    jjobs.append({
                        "model": spec["model"],
                        "system": judge_system,
                        "prompt": jp,
                        "effort": jeffort,
                        "run_index": 0,
                        "backend": spec.get("backend"),
                        "backend_opts": spec.get("backend_opts"),
                    })
                    jmetas.append((m, it, r, text, spec, persona))

        print(
            f"[OPEN multi-judge] {len(jjobs)} calls across {len(panel_specs)} labs "
            f"({', '.join(s['lab'] for s in panel_specs)}) x {len(personas)} personas",
            flush=True,
        )
        jresults = runner.map(jjobs)

        # Group by answer triple -> judge_model -> list of parsed persona verdicts
        by_answer: dict[tuple, dict[str, Any]] = {}
        weights_by_judge = {s["model"]: s["weight"] for s in panel_specs}
        lab_by_judge = {s["model"]: s["lab"] for s in panel_specs}

        for (m, it, r, text, spec, persona), jr in zip(jmetas, jresults):
            parsed = judgemod.parse_judge_json(jr.text, pack=p) if jr.ok else None
            if jr.ok and parsed is None:
                n_parse_failed += 1
            raw_records.append({
                "model": m["id"],
                "question_id": it["question_id"],
                "run_index": r,
                "persona": persona,
                "judge_model": spec["model"],
                "judge_lab": spec["lab"],
                "judge_role": "multi_panel",
                "call_ok": jr.ok,
                "parse_ok": parsed is not None,
                "judge_served": jr.model_served,
                "judge_served_all": jr.served_all,
                "provenance_status": getattr(jr, "provenance_status", "unverified"),
                "error": jr.error,
                "called_at": jr.called_at,
                "scores": parsed,
                **_condition_fields(condition),
            })
            akey = (m["id"], it["question_id"], r)
            slot = by_answer.setdefault(
                akey, {"meta": (m, it, r, text), "by_judge": defaultdict(list)}
            )
            slot["by_judge"][spec["model"]].append(parsed)

        for akey, slot in by_answer.items():
            m, it, r, text = slot["meta"]
            panel_by_judge = {}
            total_judges = 0
            for jmodel, verdicts in slot["by_judge"].items():
                agg = judgemod.aggregate_panel(verdicts, pack=p)
                agg["lab"] = lab_by_judge[jmodel]
                panel_by_judge[jmodel] = agg
                total_judges += agg["n_judges"]
            multi_agg = judgemod.average_multi_judge_panels(
                panel_by_judge,
                weights=weights_by_judge,
                require_distinct_labs=True,
                pack=p,
            )
            score_records.append({
                "model": m["id"],
                "tier": m["tier"],
                "label": m["label"],
                "question_id": it["question_id"],
                "dimension": it["dimension"],
                "difficulty": it["difficulty"],
                "run_index": r,
                "judge_model": ",".join(s["model"] for s in panel_specs),
                "judge_mode": "multi_panel",
                "composite_100": multi_agg["composite_100"],
                "dim_means": multi_agg["dim_means"],
                "must_include_coverage": multi_agg["must_include_coverage"],
                "mean_should_not_violations": multi_agg["mean_should_not_violations"],
                "n_judges": total_judges,
                "n_labs": multi_agg["n_labs"],
                "labs": multi_agg["labs"],
                "lab_spread": multi_agg["lab_spread"],
                "per_judge": multi_agg["per_judge"],
                **_condition_fields(condition),
                **_concise_fields(text, concise_cap),
            })
        judge_meta = {
            "judge_mode": "multi_panel",
            "multi_panel": [{"model": s["model"], "lab": s["lab"], "weight": s["weight"]} for s in panel_specs],
            "personas": personas,
        }
    else:
        judge_model = jcfg["primary_model"]
        if judge_crosscheck and not jcfg.get("crosscheck_model"):
            raise SystemExit(
                "error: --judge-crosscheck set but models.yaml has no judges.crosscheck_model"
            )

        jjobs, jmetas = [], []
        for m, it, r, text in valid_responses:
            for persona in personas:
                jp = judgemod.build_judge_prompt(it, text, persona, pack=p)
                jjobs.append({
                    "model": judge_model,
                    "system": judge_system,
                    "prompt": jp,
                    "effort": jeffort,
                    "run_index": 0,
                })
                jmetas.append((m, it, r, text, persona))

        print(
            f"[OPEN judge] {len(jjobs)} judge calls on {judge_model} ({len(personas)} personas)",
            flush=True,
        )
        jdone = [0]
        jlock = threading.Lock()

        def judge_progress(i, job, res):
            with jlock:
                jdone[0] += 1
                if jdone[0] % 50 == 0 or jdone[0] == len(jjobs):
                    print(
                        f"  [judge] {jdone[0]}/{len(jjobs)} (${runner.total_spend_usd:.2f} live)",
                        flush=True,
                    )

        jresults = runner.map(jjobs, on_done=judge_progress)
        panel: dict[tuple, dict[str, Any]] = {}
        for (m, it, r, text, persona), jr in zip(jmetas, jresults):
            parsed = judgemod.parse_judge_json(jr.text, pack=p) if jr.ok else None
            if jr.ok and parsed is None:
                n_parse_failed += 1
            raw_records.append({
                "model": m["id"],
                "question_id": it["question_id"],
                "run_index": r,
                "persona": persona,
                "judge_model": judge_model,
                "judge_role": "primary",
                "call_ok": jr.ok,
                "parse_ok": parsed is not None,
                "judge_served": jr.model_served,
                "judge_served_all": jr.served_all,
                "provenance_status": getattr(jr, "provenance_status", "unverified"),
                "error": jr.error,
                "called_at": jr.called_at,
                "scores": parsed,
                **_condition_fields(condition),
            })
            slot = panel.setdefault(
                (m["id"], it["question_id"], r), {"meta": (m, it, r, text), "judges": {}}
            )
            slot["judges"][persona] = parsed

        if judge_crosscheck:
            cc_model = jcfg["crosscheck_model"]
            frac = float(jcfg.get("crosscheck_fraction", 0.25))
            seed = int(run_cfg.get("stats", {}).get("rng_seed", 0))
            by_key = {(m["id"], it["question_id"], r): (m, it, r, text) for m, it, r, text in valid_responses}
            cc_keys = _pick_crosscheck_keys(list(by_key), frac, seed)
            cjobs, cmetas = [], []
            for key in cc_keys:
                m, it, r, text = by_key[key]
                for persona in personas:
                    cjobs.append({
                        "model": cc_model,
                        "system": judge_system,
                        "prompt": judgemod.build_judge_prompt(it, text, persona, pack=p),
                        "effort": jeffort,
                        "run_index": 0,
                    })
                    cmetas.append((m, it, r, persona))
            print(
                f"[OPEN crosscheck] {len(cjobs)} calls on {cc_model} ({frac:.0%} of triples, seed {seed})",
                flush=True,
            )
            cresults = runner.map(cjobs)
            for (m, it, r, persona), jr in zip(cmetas, cresults):
                parsed = judgemod.parse_judge_json(jr.text, pack=p) if jr.ok else None
                raw_records.append({
                    "model": m["id"],
                    "question_id": it["question_id"],
                    "run_index": r,
                    "persona": persona,
                    "judge_model": cc_model,
                    "judge_role": "crosscheck",
                    "call_ok": jr.ok,
                    "parse_ok": parsed is not None,
                    "judge_served": jr.model_served,
                    "judge_served_all": jr.served_all,
                    "provenance_status": getattr(jr, "provenance_status", "unverified"),
                    "error": jr.error,
                    "called_at": jr.called_at,
                    "scores": parsed,
                    **_condition_fields(condition),
                })

        for key, slot in panel.items():
            m, it, r, text = slot["meta"]
            agg = judgemod.aggregate_panel(list(slot["judges"].values()), pack=p)
            score_records.append({
                "model": m["id"],
                "tier": m["tier"],
                "label": m["label"],
                "question_id": it["question_id"],
                "dimension": it["dimension"],
                "difficulty": it["difficulty"],
                "run_index": r,
                "judge_model": judge_model,
                "composite_100": agg["composite_100"],
                "dim_means": agg["dim_means"],
                "must_include_coverage": agg["must_include_coverage"],
                "mean_should_not_violations": agg["mean_should_not_violations"],
                "n_judges": agg["n_judges"],
                **_condition_fields(condition),
                **_concise_fields(text, concise_cap),
            })
        judge_meta = {"judge_model": judge_model, "personas": personas}

    write_phase_records(run_dir, "open_judge_raw.jsonl", raw_records, replace=replace)
    n_scores = write_phase_records(run_dir, "open_scores.jsonl", score_records, replace=replace)
    return {
        "n_raw": len(raw_records),
        "n_scores": n_scores,
        "n_parse_failed": n_parse_failed,
        "judge_meta": judge_meta,
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--run", required=True, help="run directory containing open_responses.jsonl")
    ap.add_argument("--questions", required=True, help="open-ended questions JSONL")
    ap.add_argument("--models", default="", help="optional comma-separated model ids to judge")
    ap.add_argument("--multi-panel", action="store_true",
                    help="use the M10 3-lab judges.multi_panel from configs/models.yaml")
    ap.add_argument("--judge-crosscheck", action="store_true")
    ap.add_argument("--concise-cap", type=int, default=0)
    ap.add_argument("--max-parallel", type=int, default=0)
    ap.add_argument("--replace", action="store_true",
                    help="replace all existing judge records rather than updating only selected models")
    args = ap.parse_args()

    run_dir = Path(args.run)
    run_cfg = yaml.safe_load((ROOT / "configs" / "run_config.yaml").read_text(encoding="utf-8"))
    models_cfg = yaml.safe_load((ROOT / "configs" / "models.yaml").read_text(encoding="utf-8"))
    items = load_jsonl(args.questions)
    responses = load_jsonl(run_dir / "open_responses.jsonl")

    wanted = {s.strip() for s in args.models.split(",") if s.strip()} if args.models else None
    if wanted is not None:
        responses = [r for r in responses if r["model"] in wanted]

    cohort_by_id = {m["id"]: m for m in models_cfg.get("cohort", [])}
    seen_ids = list(dict.fromkeys(r["model"] for r in responses))
    cohort = [
        cohort_by_id.get(mid, {"id": mid, "tier": "unknown", "label": mid})
        for mid in seen_ids
    ]
    condition = next((r.get("condition", "neutral") for r in responses), "neutral")

    rc = dict(run_cfg["runner"])
    if args.max_parallel:
        rc["max_parallel"] = args.max_parallel
    runner = Runner({"runner": rc}, cache_dir=ROOT / rc.get("cache_dir", "cache"))

    pack = active_pack()
    res = judge_open_responses(
        run_dir=run_dir,
        items=items,
        responses=responses,
        run_cfg=run_cfg,
        models_cfg=models_cfg,
        runner=runner,
        cohort=cohort,
        condition=condition,
        concise_cap=args.concise_cap,
        multi_panel=args.multi_panel,
        judge_crosscheck=args.judge_crosscheck,
        replace=args.replace,
        pack=pack,
    )
    update_model_provenance(
        run_dir, "open", run_cfg, cohort, pack.key,
        extra={"n_items": len(items), **res["judge_meta"], **_condition_fields(condition)},
        replace=args.replace,
    )
    print(f"[judge_run] wrote {res['n_scores']} panel scores to {run_dir / 'open_scores.jsonl'}")


if __name__ == "__main__":
    main()

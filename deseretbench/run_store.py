"""Model-partitioned additive result store for DeseretBench runs.

Replaces monolithic overwrite-all-models flat-file runs and ad-hoc merge_runs
prose-mangling. Each `(model_id, phase)` lives in its own partition under:

    <run_dir>/models/<safe_model_id>/<record_file>

Whenever a subset of models is run (`--models a,b`), only those models'
partitions are updated, per-model typed provenance is recorded in
`config_snapshot.json["models"][model_id][phase]` (never mutating scalar counts
or efforts into prose strings), and the top-level composite JSONL view
(`mc_responses.jsonl`, `open_responses.jsonl`, `open_judge_raw.jsonl`,
`open_scores.jsonl`) is atomically materialized across all partitions.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import time
from collections import defaultdict
from pathlib import Path
from typing import Iterable, Sequence

RECORD_FILES = (
    "mc_responses.jsonl",
    "open_responses.jsonl",
    "open_judge_raw.jsonl",
    "open_scores.jsonl",
)


def safe_model_dir(model_id: str) -> str:
    """Filesystem-safe, collision-resistant directory name for a model id."""
    slug = re.sub(r"[^A-Za-z0-9._-]+", "_", model_id.strip()).strip("_")
    h = hashlib.sha256(model_id.encode("utf-8")).hexdigest()[:8]
    return f"{slug[:64]}__{h}"


def _atomic_write_jsonl(path: Path, records: Sequence[dict]) -> int:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    with open(tmp, "w", encoding="utf-8") as fh:
        for rec in records:
            fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
    os.replace(tmp, path)
    return len(records)


def _read_jsonl(path: Path) -> list[dict]:
    if not path.exists():
        return []
    out = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            out.append(json.loads(line))
    return out


def _record_key(filename: str, rec: dict) -> tuple:
    k = (rec["model"], rec["question_id"], rec["run_index"])
    if filename == "open_judge_raw.jsonl":
        k += (rec.get("persona"), rec.get("judge_role"), rec.get("judge_model"))
    return k


def _bootstrap_legacy_partitions(run_dir: Path, filename: str) -> None:
    """If a legacy flat JSONL exists without matching model partitions, import
    its records into `models/<safe_model_id>/<filename>` before merging."""
    flat = run_dir / filename
    models_root = run_dir / "models"
    if not flat.exists():
        return
    by_model: dict[str, list[dict]] = defaultdict(list)
    for rec in _read_jsonl(flat):
        mid = rec.get("model")
        if mid:
            by_model[mid].append(rec)
    for mid, recs in by_model.items():
        part = models_root / safe_model_dir(mid) / filename
        if not part.exists():
            _atomic_write_jsonl(part, recs)


def write_phase_records(
    run_dir: str | Path,
    filename: str,
    records: Iterable[dict],
    *,
    replace: bool = False,
) -> int:
    """Write records for one or more models into partitioned storage and
    atomically materialize `<run_dir>/<filename>`.

    When `replace=False` (default), models NOT present in `records` keep their
    existing partitions untouched so `--models foo` is strictly additive.
    When `replace=True`, pre-existing partitions for `filename` are cleared.
    Returns the total number of records materialized in the composite file.
    """
    run_dir = Path(run_dir)
    run_dir.mkdir(parents=True, exist_ok=True)
    models_root = run_dir / "models"
    recs_list = list(records)

    if replace:
        if models_root.exists():
            for mdir in models_root.iterdir():
                target = mdir / filename
                if target.exists():
                    target.unlink()
    else:
        _bootstrap_legacy_partitions(run_dir, filename)

    by_model: dict[str, list[dict]] = defaultdict(list)
    for rec in recs_list:
        by_model[rec["model"]].append(rec)

    for mid, mrecs in by_model.items():
        part = models_root / safe_model_dir(mid) / filename
        _atomic_write_jsonl(part, mrecs)

    # Materialize deterministic composite view across all partitions.
    merged: list[dict] = []
    if models_root.exists():
        for mdir in sorted(models_root.iterdir()):
            part = mdir / filename
            if part.exists():
                merged.extend(_read_jsonl(part))
    return _atomic_write_jsonl(run_dir / filename, merged)


def update_model_provenance(
    run_dir: str | Path,
    phase: str,
    run_cfg: dict,
    cohort: Sequence[dict],
    pack_key: str,
    *,
    extra: dict | None = None,
    replace: bool = False,
) -> dict:
    """Update `config_snapshot.json` with exact typed per-model provenance.

    Never mutates scalar counts or effort names into prose strings: each model
    owns its own typed entry under `snap["models"][model_id][phase]`.
    """
    run_dir = Path(run_dir)
    path = run_dir / "config_snapshot.json"
    snap: dict = {}
    if path.exists():
        try:
            snap = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            snap = {}

    now = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    extra_d = dict(extra or {})
    models_map: dict = {} if replace else dict(snap.get("models") or {})

    rc_runner = run_cfg.get("runner") or {}
    default_backend = rc_runner.get("backend", "claude_cli")
    phase_effort_key = "multiple_choice" if phase == "mc" else "open_ended"
    configured_effort = (run_cfg.get("effort") or {}).get(phase_effort_key)
    n_runs_val = extra_d.get("n_runs")
    if n_runs_val is None:
        n_runs_val = (run_cfg.get("runs") or {}).get(phase_effort_key)

    for m in cohort:
        mid = m["id"]
        be = m.get("backend") or default_backend
        effort_pinned = not (be == "openai_compat" and not rc_runner.get("openai_map_effort"))
        entry = {
            "written_at": now,
            "pack": pack_key,
            "backend": be,
            "n_runs": int(n_runs_val) if n_runs_val is not None else None,
            "effort": configured_effort,
            "effort_pinned": effort_pinned,
            "condition": extra_d.get("condition", "neutral"),
        }
        if "n_items" in extra_d:
            entry["n_items"] = int(extra_d["n_items"])
        if "judge_model" in extra_d:
            entry["judge_model"] = extra_d["judge_model"]
        if "multi_panel" in extra_d:
            entry["multi_panel"] = extra_d["multi_panel"]
        if "concise_cap" in extra_d:
            entry["concise_cap"] = int(extra_d["concise_cap"])
        models_map.setdefault(mid, {})[phase] = entry

    existing_cohort = [] if replace else list((snap.get(phase) or {}).get("cohort") or [])
    merged_cohort = list(dict.fromkeys(existing_cohort + [m["id"] for m in cohort]))

    snap[phase] = {
        "written_at": now,
        "pack": pack_key,
        "cohort": merged_cohort,
        "run_config": run_cfg,
        **extra_d,
    }
    snap["models"] = models_map
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(json.dumps(snap, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    os.replace(tmp, path)
    return snap


def import_runs(
    sources: Sequence[str | Path],
    out: str | Path,
    *,
    exclude_open: frozenset[str] | set[str] = frozenset(),
    exclude_mc: frozenset[str] | set[str] = frozenset(),
) -> dict:
    """Import one or more run directories into a clean model-partitioned RunStore.

    Refuses duplicate `(model, question_id, run_index, ...)` keys and non-neutral
    records. Preserves per-model typed provenance under `models` without ever
    rewriting `run_config` scalars into prose strings.
    """
    src_paths = [Path(s) for s in sources]
    out_path = Path(out)
    out_path.mkdir(parents=True, exist_ok=True)

    counts: dict[str, int] = {}
    models_seen_by_phase: dict[str, set[str]] = {"mc": set(), "open": set()}
    for name in RECORD_FILES:
        present = [s for s in src_paths if (s / name).exists()]
        if not present:
            continue
        seen: set[tuple] = set()
        collected: list[dict] = []
        for s in present:
            for rec in _read_jsonl(s / name):
                if rec.get("condition", "neutral") != "neutral":
                    raise ValueError(
                        f"{s / name} holds {rec['condition']} records; only neutral runs can be imported"
                    )
                if name.startswith("open_") and rec["model"] in exclude_open:
                    continue
                if name == "mc_responses.jsonl" and rec["model"] in exclude_mc:
                    continue
                k = _record_key(name, rec)
                if k in seen:
                    raise ValueError(f"duplicate record {k} in {s / name}")
                seen.add(k)
                collected.append(rec)
                if name == "mc_responses.jsonl":
                    models_seen_by_phase["mc"].add(rec["model"])
                elif name in ("open_responses.jsonl", "open_scores.jsonl"):
                    models_seen_by_phase["open"].add(rec["model"])
        counts[name] = write_phase_records(out_path, name, collected, replace=True)

    snaps = {
        str(s): json.loads((s / "config_snapshot.json").read_text(encoding="utf-8"))
        for s in src_paths
        if (s / "config_snapshot.json").exists()
    }
    base = json.loads(json.dumps(next(iter(snaps.values()), {})))
    models_prov: dict[str, dict] = {}
    for src_key, sn in snaps.items():
        if isinstance(sn.get("models"), dict):
            for mid, phases in sn["models"].items():
                models_prov.setdefault(mid, {}).update(phases)
        for phase in ("mc", "open"):
            if phase not in sn:
                continue
            ph = sn[phase]
            rc = ph.get("run_config") or {}
            phase_key = "multiple_choice" if phase == "mc" else "open_ended"
            n_runs_val = ph.get("n_runs")
            if n_runs_val is None:
                n_runs_val = (rc.get("runs") or {}).get(phase_key)
            effort_val = (rc.get("effort") or {}).get(phase_key)
            for mid in ph.get("cohort") or []:
                if (phase == "mc" and mid in exclude_mc) or (phase == "open" and mid in exclude_open):
                    continue
                if mid not in models_prov or phase not in models_prov[mid]:
                    models_prov.setdefault(mid, {})[phase] = {
                        "source": src_key,
                        "n_runs": int(n_runs_val) if isinstance(n_runs_val, int) else n_runs_val,
                        "effort": effort_val,
                        "condition": ph.get("condition", "neutral"),
                    }

    base["models"] = models_prov
    base["imported_from"] = {
        "sources": sorted(snaps.keys()),
        "excluded_open": sorted(exclude_open),
        "excluded_mc": sorted(exclude_mc),
    }
    snap_path = out_path / "config_snapshot.json"
    snap_path.write_text(json.dumps(base, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return {"counts": counts, "models": sorted(models_seen_by_phase["mc"] | models_seen_by_phase["open"])}

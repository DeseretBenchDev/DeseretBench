"""CLI entrypoint for PitmanBench (`python -m deseretbench.pitman`)."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import List, Optional

from PIL import Image

from deseretbench.pitman.eval import evaluate_predictions, evaluate_synth_benchmark
from deseretbench.pitman.synth import (
    extract_three_channel_tensor,
    render_pitman_line,
    save_diagnostic_strip,
)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="python -m deseretbench.pitman",
        description="PitmanBench: 1840s-1850s Pitman shorthand synthesis and HTR benchmark harness.",
    )
    parser.add_argument(
        "--generate-sample",
        type=Path,
        default=None,
        help="Output PNG path (or directory) to write a synthetic aged-ink Pitman sample line.",
    )
    parser.add_argument(
        "--phrase",
        type=str,
        default="the people of the valley came in faith",
        help="Phrase to synthesize when using --generate-sample.",
    )
    parser.add_argument(
        "--diagnostic",
        action="store_true",
        help="Also emit a 4-row 3-channel EDT/baseline diagnostic PNG next to --generate-sample.",
    )
    parser.add_argument(
        "--eval",
        action="store_true",
        help="Run the deterministic PitmanBench-Synth separability benchmark.",
    )
    parser.add_argument(
        "--eval-predictions",
        type=Path,
        default=None,
        help="Evaluate a JSONL file of {reference, hypothesis} pairs for CER/WER/OTER.",
    )
    parser.add_argument(
        "--out",
        type=Path,
        default=None,
        help="Optional JSON path to write evaluation metrics.",
    )
    parser.add_argument(
        "--sample-dir",
        type=Path,
        default=None,
        help="Optional directory to save sample PNGs and diagnostic strips during --eval.",
    )
    parser.add_argument(
        "--position-mode",
        choices=("3pos", "2pos"),
        default="3pos",
        help="Baseline position mode: 3pos (above/on/through) or 2pos (1852 9th-ed above/on).",
    )
    parser.add_argument(
        "--seed",
        type=int,
        default=1852,
        help="Deterministic random seed (default: 1852).",
    )
    parser.add_argument(
        "--no-degradation",
        action="store_true",
        help="Disable rag-paper noise, ink feathering, and baseline wobble.",
    )
    return parser


def main(argv: Optional[List[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if not (args.generate_sample or args.eval or args.eval_predictions):
        parser.print_help()
        return 0

    degrade = not args.no_degradation

    if args.generate_sample is not None:
        rendered = render_pitman_line(
            args.phrase,
            seed=args.seed,
            add_degradation=degrade,
            position_mode=args.position_mode,
        )
        target = args.generate_sample
        if target.suffix.lower() == ".png":
            img_path = target
            img_path.parent.mkdir(parents=True, exist_ok=True)
        else:
            target.mkdir(parents=True, exist_ok=True)
            img_path = target / "pitman_sample.png"

        Image.fromarray(rendered.image_rgb, mode="RGB").save(img_path)
        payload = {
            "phrase": rendered.phrase,
            "position_mode": rendered.position_mode,
            "token_sequence": rendered.token_sequence,
            "image_path": str(img_path),
            "image_shape": list(rendered.image_rgb.shape),
        }
        if args.diagnostic:
            feats = extract_three_channel_tensor(
                rendered.image_rgb, stroke_scale_px=rendered.stroke_scale_px
            )
            diag_path = img_path.with_name(f"{img_path.stem}_3ch_diagnostic.png")
            save_diagnostic_strip(rendered, feats, diag_path)
            payload["diagnostic_path"] = str(diag_path)
        print(json.dumps(payload, indent=2))

    if args.eval:
        metrics = evaluate_synth_benchmark(
            base_seed=args.seed,
            position_mode=args.position_mode,
            add_degradation=degrade,
            sample_dir=args.sample_dir,
            metrics_out=args.out,
        )
        print(json.dumps(metrics, indent=2))

    if args.eval_predictions is not None:
        lines = args.eval_predictions.read_text(encoding="utf-8").splitlines()
        records = [json.loads(ln) for ln in lines if ln.strip()]
        report = evaluate_predictions(records)
        if args.out is not None:
            args.out.parent.mkdir(parents=True, exist_ok=True)
            args.out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
        print(json.dumps(report, indent=2))

    return 0


if __name__ == "__main__":
    sys.exit(main())

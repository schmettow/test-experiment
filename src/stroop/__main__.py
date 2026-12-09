"""Console entry point for the interaction-flow prototype."""

from __future__ import annotations

import argparse
from collections.abc import Sequence

from .console import ConsoleRunner
from .demo import build_demo_plan
from .domain.flow import ExperimentFlow


def _positive_int(value: str) -> int:
    number = int(value)
    if number < 1:
        raise argparse.ArgumentTypeError("must be at least 1")
    return number


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="stroop",
        description=(
            "Print-only Stroop interaction-flow harness. The demo plan uses "
            "placeholder trials until the real schedule generator is added."
        ),
    )
    parser.add_argument(
        "--practice-trials",
        type=_positive_int,
        default=2,
        help="number of demo practice trials (default: 2)",
    )
    parser.add_argument(
        "--main-blocks",
        type=_positive_int,
        default=2,
        help="number of demo main blocks (default: 2)",
    )
    parser.add_argument(
        "--trials-per-block",
        type=_positive_int,
        default=2,
        help="number of demo trials in each main block (default: 2)",
    )
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    plan = build_demo_plan(
        practice_trials=args.practice_trials,
        main_blocks=args.main_blocks,
        trials_per_block=args.trials_per_block,
    )
    return ConsoleRunner(ExperimentFlow(plan)).run()


if __name__ == "__main__":
    raise SystemExit(main())

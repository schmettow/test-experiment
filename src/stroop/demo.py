"""Temporary trial plans used by the print-only flow harness."""

from __future__ import annotations

from .domain.models import Block, ExperimentPlan, ResponseKey, Trial

_COLOR_ORDER: tuple[tuple[str, ResponseKey], ...] = (
    ("red", ResponseKey.D),
    ("green", ResponseKey.F),
    ("blue", ResponseKey.J),
    ("yellow", ResponseKey.K),
)
_WORDS: tuple[str, ...] = ("RED", "GREEN", "BLUE", "YELLOW")


def build_demo_plan(
    *,
    practice_trials: int = 2,
    main_blocks: int = 2,
    trials_per_block: int = 2,
) -> ExperimentPlan:
    """Build a short placeholder plan for exercising the interaction flow.

    These trials only provide word, ink-colour, and correct-key data. They are
    not a balanced experimental schedule and must be replaced by the real
    schedule generator.
    """

    if practice_trials < 1:
        raise ValueError("practice_trials must be at least 1")
    if main_blocks < 1:
        raise ValueError("main_blocks must be at least 1")
    if trials_per_block < 1:
        raise ValueError("trials_per_block must be at least 1")

    practice = tuple(
        _make_trial(f"practice-{index + 1}", index) for index in range(practice_trials)
    )
    blocks = tuple(
        Block(
            trials=tuple(
                _make_trial(
                    f"main-{block + 1}-{trial + 1}",
                    block * trials_per_block + trial,
                )
                for trial in range(trials_per_block)
            )
        )
        for block in range(main_blocks)
    )
    return ExperimentPlan(practice=practice, main_blocks=blocks)


def _make_trial(trial_id: str, sequence_index: int) -> Trial:
    ink_color, correct_key = _COLOR_ORDER[sequence_index % len(_COLOR_ORDER)]
    word = _WORDS[(sequence_index + 1) % len(_WORDS)]
    return Trial(
        trial_id=trial_id,
        word=word,
        ink_color=ink_color,
        correct_key=correct_key,
    )

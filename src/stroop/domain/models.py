"""Pure domain models for the experiment interaction flow."""

from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum
from typing import Final


class ResponseKey(StrEnum):
    """Keys accepted as colour responses."""

    D = "D"
    F = "F"
    J = "J"
    K = "K"


class Phase(StrEnum):
    """User-visible phases managed by the experiment flow."""

    CONSENT = "consent"
    PARTICIPANT_ID = "participant_id"
    INSTRUCTIONS = "instructions"
    PRACTICE_TRIAL = "practice_trial"
    PRACTICE_FEEDBACK = "practice_feedback"
    PRACTICE_SUMMARY = "practice_summary"
    MAIN_TRIAL = "main_trial"
    BREAK = "break"
    COMPLETION = "completion"
    CLOSED = "closed"
    ABORT_CONFIRM = "abort_confirm"
    ABORTED = "aborted"


TERMINAL_PHASES: Final[frozenset[Phase]] = frozenset({Phase.CLOSED, Phase.ABORTED})


@dataclass(frozen=True, slots=True)
class Trial:
    """The part of a trial needed by the interaction flow.

    Stimulus scheduling, timing, and data collection are deliberately not part
    of this prototype.
    """

    trial_id: str
    word: str
    ink_color: str
    correct_key: ResponseKey


@dataclass(frozen=True, slots=True)
class Block:
    """A sequence of main trials presented between breaks."""

    trials: tuple[Trial, ...]

    def __post_init__(self) -> None:
        if not self.trials:
            raise ValueError("A main block must contain at least one trial.")


@dataclass(frozen=True, slots=True)
class ExperimentPlan:
    """Injected trial plan that keeps the state machine independent of design."""

    practice: tuple[Trial, ...]
    main_blocks: tuple[Block, ...]

    def __post_init__(self) -> None:
        if not self.practice:
            raise ValueError("The plan must contain at least one practice trial.")
        if not self.main_blocks:
            raise ValueError("The plan must contain at least one main block.")


@dataclass(frozen=True, slots=True)
class PracticeFeedback:
    """Outcome shown after a practice response."""

    is_correct: bool
    timed_out: bool
    correct_key: ResponseKey


@dataclass(frozen=True, slots=True)
class SessionView:
    """Presentation-agnostic snapshot of what the UI needs to display.

    The view contains structured data only. Text, layout, colours, and key
    prompts belong to the presentation adapter.
    """

    phase: Phase
    participant_id: str | None = None
    trial: Trial | None = None
    trial_number: int | None = None
    trial_total: int | None = None
    block_number: int | None = None
    block_total: int | None = None
    practice_run: int | None = None
    feedback: PracticeFeedback | None = None
    practice_correct: int = 0
    practice_answered: int = 0
    completed_main_trials: int = 0

    @property
    def is_terminal(self) -> bool:
        return self.phase in TERMINAL_PHASES

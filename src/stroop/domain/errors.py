"""Domain errors raised when an event cannot be applied."""

from __future__ import annotations

from enum import StrEnum

from .models import Phase


class FlowError(Exception):
    """Base class for interaction-flow errors."""


class InvalidTransition(FlowError):
    """Raised when an event is not valid in the current phase."""

    def __init__(self, phase: Phase, event: object) -> None:
        self.phase = phase
        self.event_type = type(event).__name__
        super().__init__(
            f"{self.event_type} is not valid during phase {phase.value!r}."
        )


class ParticipantIdProblem(StrEnum):
    """Machine-readable reasons a participant ID was rejected."""

    EMPTY = "empty"
    TOO_LONG = "too_long"
    INVALID_CHARACTER = "invalid_character"


class InvalidParticipantId(FlowError):
    """Raised when participant-code validation fails."""

    def __init__(self, problem: ParticipantIdProblem) -> None:
        self.problem = problem
        super().__init__(f"Invalid participant ID: {problem.value}.")

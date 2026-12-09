"""Input events accepted by the experiment state machine."""

from __future__ import annotations

from dataclasses import dataclass

from .models import ResponseKey


@dataclass(frozen=True, slots=True)
class ConsentAccepted:
    pass


@dataclass(frozen=True, slots=True)
class ParticipantIdSubmitted:
    participant_id: str


@dataclass(frozen=True, slots=True)
class InstructionsAccepted:
    pass


@dataclass(frozen=True, slots=True)
class ResponseSubmitted:
    key: ResponseKey


@dataclass(frozen=True, slots=True)
class TrialTimedOut:
    pass


@dataclass(frozen=True, slots=True)
class FeedbackAcknowledged:
    pass


@dataclass(frozen=True, slots=True)
class PracticeRepeated:
    pass


@dataclass(frozen=True, slots=True)
class PracticeCompleted:
    pass


@dataclass(frozen=True, slots=True)
class BreakCompleted:
    pass


@dataclass(frozen=True, slots=True)
class CompletionAcknowledged:
    pass


@dataclass(frozen=True, slots=True)
class AbortRequested:
    pass


@dataclass(frozen=True, slots=True)
class AbortConfirmed:
    pass


@dataclass(frozen=True, slots=True)
class AbortCancelled:
    pass


type Event = (
    ConsentAccepted
    | ParticipantIdSubmitted
    | InstructionsAccepted
    | ResponseSubmitted
    | TrialTimedOut
    | FeedbackAcknowledged
    | PracticeRepeated
    | PracticeCompleted
    | BreakCompleted
    | CompletionAcknowledged
    | AbortRequested
    | AbortConfirmed
    | AbortCancelled
)

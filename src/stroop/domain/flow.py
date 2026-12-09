"""Pure event-driven state machine for the experiment interaction flow."""

from __future__ import annotations

import copy
import re
from dataclasses import dataclass, field, replace

from .errors import (
    InvalidParticipantId,
    InvalidTransition,
    ParticipantIdProblem,
)
from .events import (
    AbortCancelled,
    AbortConfirmed,
    AbortRequested,
    BreakCompleted,
    CompletionAcknowledged,
    ConsentAccepted,
    Event,
    FeedbackAcknowledged,
    InstructionsAccepted,
    ParticipantIdSubmitted,
    PracticeCompleted,
    PracticeRepeated,
    ResponseSubmitted,
    TrialTimedOut,
)
from .models import (
    TERMINAL_PHASES,
    ExperimentPlan,
    Phase,
    PracticeFeedback,
    ResponseKey,
    SessionView,
)

_PARTICIPANT_ID_PATTERN = re.compile(r"^[A-Za-z0-9_-]{1,32}$")


@dataclass(slots=True)
class _FlowState:
    phase: Phase = Phase.CONSENT
    participant_id: str | None = None

    practice_run: int = 1
    practice_index: int = 0
    practice_correct: int = 0
    practice_answered: int = 0
    feedback: PracticeFeedback | None = None

    block_index: int = 0
    trial_index: int = 0
    completed_main_trials: int = 0

    before_abort: _FlowState | None = field(default=None, repr=False)


class ExperimentFlow:
    """Consumes abstract events and owns all interaction transitions.

    The class has no dependency on a terminal, Pygame, timing, or storage. A
    presentation adapter renders :attr:`view` and translates physical input
    into the events in :mod:`stroop.domain.events`.
    """

    def __init__(self, plan: ExperimentPlan) -> None:
        self._plan = plan
        self._state = _FlowState()

    @property
    def phase(self) -> Phase:
        return self._state.phase

    @property
    def view(self) -> SessionView:
        return self._build_view()

    def handle(self, event: Event) -> None:
        """Apply one event or raise a domain error without mutating state."""

        if self._state.phase in TERMINAL_PHASES:
            raise InvalidTransition(self._state.phase, event)

        if isinstance(event, AbortRequested):
            self._request_abort()
            return

        if self._state.phase is Phase.ABORT_CONFIRM:
            self._handle_abort_confirmation(event)
            return

        match self._state.phase:
            case Phase.CONSENT:
                self._handle_consent(event)
            case Phase.PARTICIPANT_ID:
                self._handle_participant_id(event)
            case Phase.INSTRUCTIONS:
                self._handle_instructions(event)
            case Phase.PRACTICE_TRIAL:
                self._handle_practice_trial(event)
            case Phase.PRACTICE_FEEDBACK:
                self._handle_practice_feedback(event)
            case Phase.PRACTICE_SUMMARY:
                self._handle_practice_summary(event)
            case Phase.MAIN_TRIAL:
                self._handle_main_trial(event)
            case Phase.BREAK:
                self._handle_break(event)
            case Phase.COMPLETION:
                self._handle_completion(event)
            case _:
                raise InvalidTransition(self._state.phase, event)

    def _handle_consent(self, event: Event) -> None:
        if not isinstance(event, ConsentAccepted):
            raise InvalidTransition(self._state.phase, event)
        self._state.phase = Phase.PARTICIPANT_ID

    def _handle_participant_id(self, event: Event) -> None:
        if not isinstance(event, ParticipantIdSubmitted):
            raise InvalidTransition(self._state.phase, event)

        self._validate_participant_id(event.participant_id)
        self._state.participant_id = event.participant_id
        self._state.phase = Phase.INSTRUCTIONS

    def _handle_instructions(self, event: Event) -> None:
        if not isinstance(event, InstructionsAccepted):
            raise InvalidTransition(self._state.phase, event)

        self._state.practice_run = 1
        self._state.practice_index = 0
        self._state.practice_correct = 0
        self._state.practice_answered = 0
        self._state.feedback = None
        self._state.phase = Phase.PRACTICE_TRIAL

    def _handle_practice_trial(self, event: Event) -> None:
        if isinstance(event, TrialTimedOut):
            self._record_practice_feedback(timed_out=True, response_key=None)
        elif isinstance(event, ResponseSubmitted):
            self._record_practice_feedback(
                timed_out=False,
                response_key=event.key,
            )
        else:
            raise InvalidTransition(self._state.phase, event)

    def _handle_practice_feedback(self, event: Event) -> None:
        if not isinstance(event, FeedbackAcknowledged):
            raise InvalidTransition(self._state.phase, event)

        self._state.practice_index += 1
        self._state.feedback = None
        if self._state.practice_index >= len(self._plan.practice):
            self._state.phase = Phase.PRACTICE_SUMMARY
        else:
            self._state.phase = Phase.PRACTICE_TRIAL

    def _handle_practice_summary(self, event: Event) -> None:
        if isinstance(event, PracticeRepeated):
            self._state.practice_run += 1
            self._state.practice_index = 0
            self._state.practice_correct = 0
            self._state.practice_answered = 0
            self._state.feedback = None
            self._state.phase = Phase.PRACTICE_TRIAL
        elif isinstance(event, PracticeCompleted):
            self._start_main_phase()
        else:
            raise InvalidTransition(self._state.phase, event)

    def _handle_main_trial(self, event: Event) -> None:
        if isinstance(event, (ResponseSubmitted, TrialTimedOut)):
            self._complete_main_trial()
        else:
            raise InvalidTransition(self._state.phase, event)

    def _handle_break(self, event: Event) -> None:
        if not isinstance(event, BreakCompleted):
            raise InvalidTransition(self._state.phase, event)

        self._state.block_index += 1
        self._state.trial_index = 0
        self._state.phase = Phase.MAIN_TRIAL

    def _handle_completion(self, event: Event) -> None:
        if not isinstance(event, CompletionAcknowledged):
            raise InvalidTransition(self._state.phase, event)
        self._state.phase = Phase.CLOSED

    def _request_abort(self) -> None:
        if self._state.phase is Phase.ABORT_CONFIRM:
            raise InvalidTransition(self._state.phase, AbortRequested())

        self._state.before_abort = copy.deepcopy(self._state)
        self._state.phase = Phase.ABORT_CONFIRM

    def _handle_abort_confirmation(self, event: Event) -> None:
        if isinstance(event, AbortConfirmed):
            self._state.before_abort = None
            self._state.phase = Phase.ABORTED
            return

        if isinstance(event, AbortCancelled):
            if self._state.before_abort is None:
                raise InvalidTransition(self._state.phase, event)
            self._state = self._state.before_abort
            return

        raise InvalidTransition(self._state.phase, event)

    def _record_practice_feedback(
        self,
        *,
        timed_out: bool,
        response_key: ResponseKey | None,
    ) -> None:
        trial = self._plan.practice[self._state.practice_index]
        is_correct = not timed_out and response_key == trial.correct_key

        self._state.practice_answered += 1
        if is_correct:
            self._state.practice_correct += 1

        self._state.feedback = PracticeFeedback(
            is_correct=is_correct,
            timed_out=timed_out,
            correct_key=trial.correct_key,
        )
        self._state.phase = Phase.PRACTICE_FEEDBACK

    def _start_main_phase(self) -> None:
        self._state.block_index = 0
        self._state.trial_index = 0
        self._state.completed_main_trials = 0
        self._state.feedback = None
        self._state.phase = Phase.MAIN_TRIAL

    def _complete_main_trial(self) -> None:
        self._state.completed_main_trials += 1
        self._state.trial_index += 1

        current_block = self._plan.main_blocks[self._state.block_index]
        if self._state.trial_index < len(current_block.trials):
            return

        if self._state.block_index == len(self._plan.main_blocks) - 1:
            self._state.phase = Phase.COMPLETION
        else:
            self._state.phase = Phase.BREAK

    @staticmethod
    def _validate_participant_id(participant_id: str) -> None:
        if participant_id == "":
            raise InvalidParticipantId(ParticipantIdProblem.EMPTY)
        if len(participant_id) > 32:
            raise InvalidParticipantId(ParticipantIdProblem.TOO_LONG)
        if _PARTICIPANT_ID_PATTERN.fullmatch(participant_id) is None:
            raise InvalidParticipantId(ParticipantIdProblem.INVALID_CHARACTER)

    def _build_view(self) -> SessionView:
        state = self._state
        view = SessionView(
            phase=state.phase,
            participant_id=state.participant_id,
            practice_run=state.practice_run,
            practice_correct=state.practice_correct,
            practice_answered=state.practice_answered,
            completed_main_trials=state.completed_main_trials,
        )

        if state.phase in (Phase.PRACTICE_TRIAL, Phase.PRACTICE_FEEDBACK):
            trial = self._plan.practice[state.practice_index]
            return self._replace_view(
                view,
                trial=trial,
                trial_number=state.practice_index + 1,
                trial_total=len(self._plan.practice),
                feedback=(
                    state.feedback if state.phase is Phase.PRACTICE_FEEDBACK else None
                ),
            )

        if state.phase is Phase.PRACTICE_SUMMARY:
            return view

        if state.phase is Phase.MAIN_TRIAL:
            block = self._plan.main_blocks[state.block_index]
            trial = block.trials[state.trial_index]
            return self._replace_view(
                view,
                trial=trial,
                trial_number=state.trial_index + 1,
                trial_total=len(block.trials),
                block_number=state.block_index + 1,
                block_total=len(self._plan.main_blocks),
            )

        if state.phase is Phase.BREAK:
            return self._replace_view(
                view,
                block_number=state.block_index + 1,
                block_total=len(self._plan.main_blocks),
            )

        return view

    @staticmethod
    def _replace_view(view: SessionView, **changes: object) -> SessionView:
        return replace(view, **changes)

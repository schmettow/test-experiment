from __future__ import annotations

import pytest

from stroop.demo import build_demo_plan
from stroop.domain.errors import (
    InvalidParticipantId,
    InvalidTransition,
    ParticipantIdProblem,
)
from stroop.domain.events import (
    AbortCancelled,
    AbortConfirmed,
    AbortRequested,
    BreakCompleted,
    CompletionAcknowledged,
    ConsentAccepted,
    FeedbackAcknowledged,
    InstructionsAccepted,
    ParticipantIdSubmitted,
    PracticeCompleted,
    PracticeRepeated,
    ResponseSubmitted,
    TrialTimedOut,
)
from stroop.domain.flow import ExperimentFlow
from stroop.domain.models import (
    Block,
    ExperimentPlan,
    Phase,
    ResponseKey,
    Trial,
)


def _trial(trial_id: str, correct_key: ResponseKey) -> Trial:
    return Trial(
        trial_id=trial_id,
        word="BLUE",
        ink_color="red",
        correct_key=correct_key,
    )


def _plan() -> ExperimentPlan:
    return ExperimentPlan(
        practice=(
            _trial("practice-1", ResponseKey.D),
            _trial("practice-2", ResponseKey.F),
        ),
        main_blocks=(
            Block(
                (
                    _trial("main-1-1", ResponseKey.D),
                    _trial("main-1-2", ResponseKey.F),
                )
            ),
            Block(
                (
                    _trial("main-2-1", ResponseKey.D),
                    _trial("main-2-2", ResponseKey.F),
                )
            ),
        ),
    )


def _flow_to_practice() -> ExperimentFlow:
    flow = ExperimentFlow(_plan())
    flow.handle(ConsentAccepted())
    flow.handle(ParticipantIdSubmitted("P001"))
    flow.handle(InstructionsAccepted())
    return flow


def _start_main() -> ExperimentFlow:
    flow = _flow_to_practice()
    while flow.phase is Phase.PRACTICE_TRIAL:
        trial = flow.view.trial
        assert trial is not None
        flow.handle(ResponseSubmitted(trial.correct_key))
        flow.handle(FeedbackAcknowledged())

    assert flow.phase is Phase.PRACTICE_SUMMARY
    flow.handle(PracticeCompleted())
    return flow


def test_initial_flow_reaches_first_practice_trial() -> None:
    flow = ExperimentFlow(_plan())
    assert flow.view.phase is Phase.CONSENT

    flow.handle(ConsentAccepted())
    assert flow.view.phase is Phase.PARTICIPANT_ID

    flow.handle(ParticipantIdSubmitted("P001"))
    assert flow.view.phase is Phase.INSTRUCTIONS
    assert flow.view.participant_id == "P001"

    flow.handle(InstructionsAccepted())
    view = flow.view
    assert view.phase is Phase.PRACTICE_TRIAL
    assert view.trial is not None
    assert view.trial.trial_id == "practice-1"
    assert (view.trial_number, view.trial_total) == (1, 2)
    assert view.practice_run == 1


@pytest.mark.parametrize(
    ("participant_id", "problem"),
    [
        ("", ParticipantIdProblem.EMPTY),
        ("A" * 33, ParticipantIdProblem.TOO_LONG),
        ("bad id", ParticipantIdProblem.INVALID_CHARACTER),
        ("name!", ParticipantIdProblem.INVALID_CHARACTER),
    ],
)
def test_invalid_participant_ids_leave_phase_unchanged(
    participant_id: str,
    problem: ParticipantIdProblem,
) -> None:
    flow = ExperimentFlow(_plan())
    flow.handle(ConsentAccepted())

    with pytest.raises(InvalidParticipantId) as error:
        flow.handle(ParticipantIdSubmitted(participant_id))

    assert error.value.problem is problem
    assert flow.view.phase is Phase.PARTICIPANT_ID


def test_practice_feedback_summary_and_repeat() -> None:
    flow = _flow_to_practice()

    flow.handle(ResponseSubmitted(ResponseKey.J))
    feedback_view = flow.view
    assert feedback_view.phase is Phase.PRACTICE_FEEDBACK
    assert feedback_view.feedback is not None
    assert feedback_view.feedback.is_correct is False
    assert feedback_view.feedback.timed_out is False
    assert feedback_view.feedback.correct_key is ResponseKey.D
    assert feedback_view.practice_correct == 0
    assert feedback_view.practice_answered == 1

    flow.handle(FeedbackAcknowledged())
    assert flow.view.phase is Phase.PRACTICE_TRIAL
    assert flow.view.trial is not None
    assert flow.view.trial.trial_id == "practice-2"

    flow.handle(TrialTimedOut())
    timeout_view = flow.view
    assert timeout_view.feedback is not None
    assert timeout_view.feedback.timed_out is True
    assert timeout_view.feedback.is_correct is False
    assert timeout_view.practice_answered == 2

    flow.handle(FeedbackAcknowledged())
    summary = flow.view
    assert summary.phase is Phase.PRACTICE_SUMMARY
    assert (summary.practice_correct, summary.practice_answered) == (0, 2)

    flow.handle(PracticeRepeated())
    repeated = flow.view
    assert repeated.phase is Phase.PRACTICE_TRIAL
    assert repeated.practice_run == 2
    assert (repeated.practice_correct, repeated.practice_answered) == (0, 0)

    while flow.phase is Phase.PRACTICE_TRIAL:
        trial = flow.view.trial
        assert trial is not None
        flow.handle(ResponseSubmitted(trial.correct_key))
        flow.handle(FeedbackAcknowledged())

    summary = flow.view
    assert summary.phase is Phase.PRACTICE_SUMMARY
    assert (summary.practice_correct, summary.practice_answered) == (2, 2)


def test_main_blocks_break_and_completion() -> None:
    flow = _start_main()

    view = flow.view
    assert view.phase is Phase.MAIN_TRIAL
    assert (view.block_number, view.block_total) == (1, 2)
    assert (view.trial_number, view.trial_total) == (1, 2)
    assert view.completed_main_trials == 0

    flow.handle(ResponseSubmitted(ResponseKey.D))
    assert flow.view.phase is Phase.MAIN_TRIAL
    assert flow.view.completed_main_trials == 1
    assert flow.view.trial_number == 2

    flow.handle(TrialTimedOut())
    assert flow.view.phase is Phase.BREAK
    assert flow.view.completed_main_trials == 2
    assert flow.view.block_number == 1

    flow.handle(BreakCompleted())
    assert flow.view.phase is Phase.MAIN_TRIAL
    assert flow.view.block_number == 2
    assert flow.view.trial_number == 1
    assert flow.view.completed_main_trials == 2

    flow.handle(ResponseSubmitted(ResponseKey.F))
    flow.handle(TrialTimedOut())

    completed = flow.view
    assert completed.phase is Phase.COMPLETION
    assert completed.completed_main_trials == 4

    flow.handle(CompletionAcknowledged())
    assert flow.view.phase is Phase.CLOSED


def test_abort_cancel_restores_exact_view_and_abort_keeps_count() -> None:
    flow = _start_main()
    flow.handle(ResponseSubmitted(ResponseKey.D))
    view_before_abort = flow.view

    flow.handle(AbortRequested())
    assert flow.view.phase is Phase.ABORT_CONFIRM

    flow.handle(AbortCancelled())
    assert flow.view == view_before_abort

    flow.handle(AbortRequested())
    flow.handle(AbortConfirmed())

    aborted = flow.view
    assert aborted.phase is Phase.ABORTED
    assert aborted.completed_main_trials == 1
    assert flow.view.is_terminal


def test_invalid_events_do_not_mutate_state() -> None:
    flow = ExperimentFlow(_plan())

    with pytest.raises(InvalidTransition):
        flow.handle(ResponseSubmitted(ResponseKey.D))
    assert flow.view.phase is Phase.CONSENT

    with pytest.raises(InvalidTransition):
        flow.handle(AbortConfirmed())
    assert flow.view.phase is Phase.CONSENT

    flow.handle(ConsentAccepted())
    flow.handle(ParticipantIdSubmitted("P001"))
    flow.handle(InstructionsAccepted())
    flow.handle(AbortRequested())

    with pytest.raises(InvalidTransition):
        flow.handle(AbortRequested())
    assert flow.view.phase is Phase.ABORT_CONFIRM


def test_terminal_session_rejects_further_events() -> None:
    flow = _start_main()
    flow.handle(AbortRequested())
    flow.handle(AbortConfirmed())

    with pytest.raises(InvalidTransition):
        flow.handle(ConsentAccepted())


def test_demo_plan_builds_requested_counts() -> None:
    plan = build_demo_plan(
        practice_trials=3,
        main_blocks=2,
        trials_per_block=4,
    )

    assert len(plan.practice) == 3
    assert len(plan.main_blocks) == 2
    assert all(len(block.trials) == 4 for block in plan.main_blocks)
    assert all(trial.correct_key in ResponseKey for trial in plan.practice)

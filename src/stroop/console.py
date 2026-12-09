"""Print-based presentation adapter for the interaction-flow prototype."""

from __future__ import annotations

from collections.abc import Callable

from .domain.errors import (
    InvalidParticipantId,
    InvalidTransition,
    ParticipantIdProblem,
)
from .domain.events import (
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
from .domain.flow import ExperimentFlow
from .domain.models import Phase, ResponseKey, SessionView

InputFn = Callable[[str], str]
OutputFn = Callable[[str], None]

_ACKNOWLEDGE_EVENTS: dict[Phase, type] = {
    Phase.CONSENT: ConsentAccepted,
    Phase.INSTRUCTIONS: InstructionsAccepted,
    Phase.PRACTICE_FEEDBACK: FeedbackAcknowledged,
    Phase.BREAK: BreakCompleted,
    Phase.COMPLETION: CompletionAcknowledged,
}


class ConsoleRunner:
    """Drive an :class:`ExperimentFlow` using console input and output."""

    def __init__(
        self,
        flow: ExperimentFlow,
        *,
        input_fn: InputFn = input,
        output_fn: OutputFn = print,
        prompt: str = "> ",
    ) -> None:
        self._flow = flow
        self._input = input_fn
        self._output = output_fn
        self._prompt = prompt

    def run(self) -> int:
        self._emit(
            "Stroop interaction-flow harness",
            "Print/input only. Type !abort at any prompt to simulate Escape "
            "or window close.",
        )

        while True:
            view = self._flow.view
            self._render(view)

            if view.is_terminal:
                return 0 if view.phase is Phase.CLOSED else 2

            try:
                raw = self._input(self._prompt)
            except EOFError:
                self._emit("Input closed.")
                return 1
            except KeyboardInterrupt:
                self._emit("Interrupted.")
                return 130

            event = self._translate(view.phase, raw)
            if event is None:
                self._emit("Unrecognized input.")
                continue

            try:
                self._flow.handle(event)
            except InvalidParticipantId as error:
                self._emit(self._participant_error_text(error.problem))
            except InvalidTransition:
                self._emit("That action is not valid in the current state.")

    def _translate(self, phase: Phase, raw: str) -> Event | None:
        command = raw.strip()
        lowered = command.lower()

        if lowered == "!abort" and phase is not Phase.ABORT_CONFIRM:
            return AbortRequested()

        if phase in _ACKNOWLEDGE_EVENTS:
            if command == "":
                return _ACKNOWLEDGE_EVENTS[phase]()
            return None

        match phase:
            case Phase.PARTICIPANT_ID:
                return ParticipantIdSubmitted(raw)
            case Phase.PRACTICE_TRIAL | Phase.MAIN_TRIAL:
                upper = command.upper()
                if upper == "T":
                    return TrialTimedOut()
                try:
                    return ResponseSubmitted(ResponseKey(upper))
                except ValueError:
                    return None
            case Phase.PRACTICE_SUMMARY:
                if lowered == "r":
                    return PracticeRepeated()
                if command == "":
                    return PracticeCompleted()
                return None
            case Phase.ABORT_CONFIRM:
                if lowered == "y":
                    return AbortConfirmed()
                if lowered == "n":
                    return AbortCancelled()
                return None
            case _:
                return None

    def _render(self, view: SessionView) -> None:
        if view.phase is Phase.CONSENT:
            self._emit(
                "",
                "=" * 64,
                "CONSENT (placeholder)",
                "This print-only harness exists to test the session flow.",
                "Press Enter to acknowledge and continue.",
            )
            return

        if view.phase is Phase.PARTICIPANT_ID:
            self._emit(
                "",
                "=" * 64,
                "PARTICIPANT CODE",
                "Enter 1-32 characters using letters, digits, '_' or '-'.",
                "Use a pseudonymous code, not a name.",
            )
            return

        if view.phase is Phase.INSTRUCTIONS:
            self._emit(
                "",
                "=" * 64,
                "INSTRUCTIONS",
                "Respond to the INK COLOUR and ignore the word.",
                "red = D, green = F, blue = J, yellow = K",
                "Answer as quickly and accurately as possible.",
                "Practice gives feedback. Main trials do not.",
                "Press Enter to start practice.",
            )
            return

        if view.phase in (Phase.PRACTICE_TRIAL, Phase.MAIN_TRIAL):
            self._render_trial(view)
            return

        if view.phase is Phase.PRACTICE_FEEDBACK:
            self._render_feedback(view)
            return

        if view.phase is Phase.PRACTICE_SUMMARY:
            accuracy = (
                100.0 * view.practice_correct / view.practice_answered
                if view.practice_answered
                else 0.0
            )
            self._emit(
                "",
                "=" * 64,
                f"PRACTICE SUMMARY (run {view.practice_run})",
                f"Accuracy: {view.practice_correct}/{view.practice_answered} "
                f"({accuracy:.1f}%)",
                "R = repeat practice, Enter = continue, !abort = abort.",
            )
            return

        if view.phase is Phase.BREAK:
            self._emit(
                "",
                "=" * 64,
                f"BREAK: block {view.block_number}/{view.block_total} complete",
                f"Main trials completed: {view.completed_main_trials}",
                "Press Enter when ready to continue.",
            )
            return

        if view.phase is Phase.COMPLETION:
            self._emit(
                "",
                "=" * 64,
                "SESSION COMPLETE",
                f"Main trials completed: {view.completed_main_trials}",
                "Press Enter to close.",
            )
            return

        if view.phase is Phase.CLOSED:
            self._emit("Session closed.")
            return

        if view.phase is Phase.ABORT_CONFIRM:
            self._emit("", "Abort this session? y/n")
            return

        if view.phase is Phase.ABORTED:
            self._emit(
                "Session aborted.",
                f"Main trials completed before abort: {view.completed_main_trials}",
            )
            return

        raise RuntimeError(f"Unsupported phase: {view.phase}")

    def _render_trial(self, view: SessionView) -> None:
        if view.trial is None:
            raise RuntimeError("Trial view is missing trial data.")

        if view.phase is Phase.PRACTICE_TRIAL:
            heading = (
                f"PRACTICE {view.trial_number}/{view.trial_total} "
                f"(run {view.practice_run})"
            )
        else:
            heading = (
                f"MAIN {view.trial_number}/{view.trial_total} | "
                f"BLOCK {view.block_number}/{view.block_total}"
            )

        self._emit(
            "",
            "-" * 64,
            heading,
            f"Word: {view.trial.word}",
            f"Ink: {view.trial.ink_color.upper()}",
            "Response: D/F/J/K, T = timeout, !abort = abort",
        )

    def _render_feedback(self, view: SessionView) -> None:
        if view.feedback is None or view.trial is None:
            raise RuntimeError("Feedback view is missing feedback data.")

        if view.feedback.timed_out:
            outcome = "Too slow."
        elif view.feedback.is_correct:
            outcome = "Correct."
        else:
            outcome = "Incorrect."

        self._emit(
            "",
            f"PRACTICE FEEDBACK {view.trial_number}/{view.trial_total}",
            outcome,
            f"Ink was {view.trial.ink_color.upper()} "
            f"({view.feedback.correct_key.value}).",
            "Press Enter to continue.",
        )

    def _emit(self, *lines: str) -> None:
        for line in lines:
            self._output(line)

    @staticmethod
    def _participant_error_text(problem: ParticipantIdProblem) -> str:
        match problem:
            case ParticipantIdProblem.EMPTY:
                return "Participant code is required."
            case ParticipantIdProblem.TOO_LONG:
                return "Participant code must be at most 32 characters."
            case ParticipantIdProblem.INVALID_CHARACTER:
                return "Use only letters, digits, '_' or '-'."

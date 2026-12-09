from __future__ import annotations

from collections.abc import Iterator

from stroop.console import ConsoleRunner
from stroop.demo import build_demo_plan
from stroop.domain.flow import ExperimentFlow


def _runner(
    responses: list[str],
) -> tuple[ConsoleRunner, list[str], Iterator[str]]:
    iterator = iter(responses)
    output: list[str] = []

    def fake_input(prompt: str) -> str:
        return next(iterator)

    flow = ExperimentFlow(
        build_demo_plan(
            practice_trials=1,
            main_blocks=1,
            trials_per_block=1,
        )
    )
    return (
        ConsoleRunner(
            flow,
            input_fn=fake_input,
            output_fn=output.append,
        ),
        output,
        iterator,
    )


def test_console_completes_a_short_session() -> None:
    runner, output, iterator = _runner(
        [
            "",  # consent
            "P001",  # participant code
            "",  # instructions
            "D",  # correct practice response
            "",  # practice feedback
            "",  # continue from practice summary
            "D",  # correct main response
            "",  # close completion screen
        ]
    )

    assert runner.run() == 0
    assert next(iterator, None) is None

    text = "\n".join(output)
    assert "PRACTICE FEEDBACK" in text
    assert "Accuracy: 1/1 (100.0%)" in text
    assert "SESSION COMPLETE" in text
    assert "Session closed." in text
    assert "KeyError" not in text


def test_console_handles_timeout_and_reports_too_slow() -> None:
    runner, output, iterator = _runner(
        [
            "",
            "P001",
            "",
            "T",  # timeout during practice
            "",
            "",
            "T",  # timeout during main
            "",
        ]
    )

    assert runner.run() == 0
    assert next(iterator, None) is None
    assert "Too slow." in "\n".join(output)


def test_console_retries_invalid_participant_id_and_aborts() -> None:
    runner, output, iterator = _runner(
        [
            "",  # consent
            "",  # invalid, empty participant code
            "P001",  # retry with valid code
            "",  # instructions
            "!abort",  # abort from first practice trial
            "y",  # confirm abort
        ]
    )

    assert runner.run() == 2
    assert next(iterator, None) is None

    text = "\n".join(output)
    assert "Participant code is required." in text
    assert "Abort this session? y/n" in text
    assert "Session aborted." in text

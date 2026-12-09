# Stroop experiment

A colour-word Stroop experiment for local desktop use. The current milestone is a
**print-only interaction-flow prototype**: it implements event handling and the session state
machine, with placeholder trials, while the real Pygame UI, timing, balanced schedule, and data
storage are still to come.

## Architecture

Business logic and presentation are deliberately separate:

- `src/stroop/domain/` contains models, events, errors, and the pure `ExperimentFlow` state
  machine. It has no terminal, Pygame, timing, or storage dependencies.
- `src/stroop/console.py` is the temporary presentation adapter. It owns all `print` and
  `input` calls and translates console input into domain events.
- `src/stroop/demo.py` supplies short placeholder trial plans for exercising the flow.

## Run

Requires Python 3.13 and [uv](https://docs.astral.sh/uv/).

```sh
uv sync
uv run stroop
```

The default demo has 2 practice trials, 2 main blocks, and 2 trials per block. For a longer
flow test:

```sh
uv run stroop --practice-trials 12 --main-blocks 4 --trials-per-block 24
```

The trial contents are placeholders; these options only change flow counts.

## Controls

| Input | Meaning |
|---|---|
| `Enter` | Acknowledge the current screen |
| `D` / `F` / `J` / `K` | Colour response |
| `T` | Simulate a response timeout |
| `R` | Repeat practice on the practice-summary screen |
| `!abort` | Simulate Escape or window-close at any prompt |
| `y` / `n` | Confirm or cancel an abort |

## Test

```sh
uv run pytest
```

## Install as a uv tool

From a local checkout:

```sh
uv tool install .
stroop
```

To remove it:

```sh
uv tool uninstall test-experiment
```

The installed package exposes the `stroop` command. The project can also be built explicitly
with `uv build`.

## Documentation

- [Software specification](docs/SPECIFICATION.md)
- [Project plan](docs/PROJECT_PLAN.md)

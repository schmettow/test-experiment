# Stroop Task Experiment — Software Specification

| Field | Value |
|---|---|
| Status | Draft for scientific and technical review |
| Version | 0.1 |
| Date | 2026-12-09 |
| Target platform | Local desktop experiment, Python 3.11+, Pygame |
| Related documents | [Project plan](PROJECT_PLAN.md) |

This document proposes a complete baseline for a colour-word Stroop experiment. Defaults in
this document are intended to be usable as-is, but they require sign-off before implementation
because trial counts, timing, and response mapping are experimental-design decisions.

## 1. Overview

### 1.1 Purpose

Build a self-contained desktop application that runs a single-session colour-word Stroop task,
collects keyboard responses and response times, and writes analysis-ready local data. The
application must be simple enough for a researcher to launch and supervise, while being
reproducible enough for a controlled experiment.

The participant sees a colour word (for example, `RED`) printed in coloured ink. Their task is
to identify the **ink colour** and press the corresponding key while ignoring the word's
meaning. The experiment includes congruent, incongruent, and neutral trials, a practice block
with feedback, and four main blocks separated by self-paced breaks.

### 1.2 Product summary

- Local, offline Pygame application with no external services.
- Keyboard-only experimental task with an on-screen Pygame GUI for instructions and session
  management.
- Four colours, three congruency conditions, and balanced trial counts.
- Practice with accuracy feedback; no correctness feedback during main trials.
- Raw trial data written to CSV, with a JSON sidecar containing session metadata.
- Reproducible stimulus order via a stored random seed and recorded response mapping.

### 1.3 In scope

- A single participant and single experimental session per launch.
- Consent acknowledgement, participant code entry, instructions, practice, main trials, breaks,
  completion, and abort handling.
- Fixed four-choice keyboard responses.
- Local data storage and sufficient metadata for later analysis and quality control.
- Development tests and a pilot-ready release.

### 1.4 Out of scope

- Online or remote participation.
- Voice, touch, mouse, eye-tracking, EEG, or button-box responses.
- Adaptive or psychophysical staircase procedures.
- Participant demographic questionnaires.
- Central participant scheduling, databases, or cloud storage.
- Multi-language/localised stimuli.
- Automatic statistical analysis or a results dashboard.
- Colour-vision screening or accessibility accommodations that alter the colour-identification
  task.
- Clinical or diagnostic use.
- Hardware-validated display timing (photodiode or high-speed camera).

## 2. Scientific design

### 2.1 Task

On each trial, one word is displayed in the centre of the screen. The word is one of the four
colour names or the neutral string `XXXX`. The participant reports the ink colour by pressing
a mapped key. They are instructed to respond as quickly and accurately as possible and to
ignore the word's meaning.

The next trial begins automatically after the response or timeout and a short inter-trial
interval. The stimulus is response-terminated: a valid keypress removes the word immediately.

### 2.2 Stimuli and response mapping

| Ink colour | Word shown when congruent | Ink colour (sRGB) | Response key |
|---|---|---|---|
| Red | `RED` | `#D62828` | `D` |
| Green | `GREEN` | `#2E9E44` | `F` |
| Blue | `BLUE` | `#1F5FBF` | `J` |
| Yellow | `YELLOW` | `#F4C430` | `K` |

Design rules:

- Stimuli are uppercase, centred, and rendered in one bundled bold sans-serif font.
- The neutral stimulus is the string `XXXX`, shown in one of the four ink colours.
- The word and ink colour are selected according to the condition:
  - **Congruent:** word meaning equals ink colour.
  - **Incongruent:** word meaning differs from ink colour.
  - **Neutral:** word is `XXXX`.
- The response mapping is fixed for v1 and displayed during instructions and practice. It is
  recorded in the session metadata. Because every colour appears equally often in every
  condition, mapping-specific effects are balanced with respect to condition averages.
- During main trials, the key legend is **not** displayed. It is shown only on instruction,
  practice, practice-summary, and break screens.

### 2.3 Conditions

| Condition | Example | Purpose |
|---|---|---|
| Congruent | `RED` in red ink | Baseline condition in which word and ink agree |
| Incongruent | `RED` in blue ink | Measures interference from word reading |
| Neutral | `XXXX` in blue ink | Ink-colour baseline without a colour word |

The neutral condition is included by default so that facilitation and interference can be
separated rather than inferred from a single congruent-versus-incongruent contrast.

### 2.4 Trial count and balance

The default is eight repetitions per ink-colour × condition cell.

| Quantity | Count |
|---|---:|
| Ink colours | 4 |
| Conditions | 3 |
| Repetitions per cell | 8 |
| Main trials | 96 |
| Main trials per condition | 32 |
| Main trials per ink colour | 24 |
| Main blocks | 4 |
| Main trials per block | 24 |
| Practice trials | 12 |

Incongruent trials are balanced as far as the cell size permits:

- Each ink colour is paired with each of the three other words.
- Each ink colour has 8 incongruent trials, distributed 3/3/2 across the three other words.
- The 2-trial remainder is rotated across ink colours so that each word appears in exactly
  8 incongruent trials overall.
- Across the 12 possible incongruent word/ink pairs, every pair occurs 2 or 3 times; no pair
  is omitted.
- Each word appears in 8 congruent and 8 incongruent trials overall. `XXXX` appears in all
  32 neutral trials.

The practice set contains one trial for every ink-colour × condition cell (12 trials). Each
colour and each condition therefore appears three times in practice.

### 2.5 Practice and main blocks

- Practice is mandatory. It uses the same stimulus and timing rules as main trials, with
  correctness feedback after each response.
- After practice, a summary shows practice accuracy. The participant may repeat practice
  (`R`) or continue to the main experiment (`Enter`). Each repetition uses the same 12 cells
  in a new constrained shuffle. Practice repetitions are recorded and excluded from primary
  analysis.
- Main trials provide no correctness or speed feedback.
- Main trials are divided into four consecutive blocks of 24 trials.
- Blocks exist only to provide rest. Block number is not an experimental factor and trial
  order is not balanced within each block.
- After blocks 1–3, a self-paced break screen shows progress and waits for `Space` or `Enter`.
  The participant may take as long as needed. There is no break after block 4.

Estimated active task time is approximately 5–8 minutes, excluding setup and breaks.

### 2.6 Randomization and reproducibility

- Practice and main schedules are generated separately.
- The main schedule is a constrained random permutation of all 96 planned trials.
- Randomization constraints:
  - The exact same word + ink-colour combination is not presented on two consecutive trials.
  - No more than three consecutive trials share the same ink colour, and therefore the same
    correct response.
  - All other ordering is random.
- The practice set is shuffled with the same “no immediate exact repeat” rule.
- Randomness comes from a cryptographically seeded generator. The actual 64-bit seed is stored
  in session metadata.
- A command-line seed option exists for testing and exact replication. Production sessions use
  a fresh seed by default.
- The presented order is also stored trial-by-trial in the CSV, so the original schedule can
  always be reconstructed from the data.
- If a valid schedule cannot be generated after a bounded number of attempts, the application
  must fail with a clear error rather than silently relaxing the constraints.

### 2.7 Dependent measures

For each main trial, the system records the response, correctness, timeout status, and
response time. The primary derived measures are:

- Mean or median RT for correct main trials, separately by condition.
- Accuracy (proportion correct) by condition.
- Stroop interference, calculated as incongruent minus congruent RT or accuracy.
- Neutral-baseline contrasts, if the neutral condition is retained.

Practice trials are excluded from the primary analysis. Incorrect and timed-out trials are
retained in the raw data but excluded from correct-RT summaries. No automatic outlier removal
is applied in the experiment application.

## 3. Participant experience

### 3.1 Session flow

```mermaid
flowchart TD
    A[Launch and validate configuration] --> B[Consent acknowledgement]
    B --> C[Enter participant code]
    C --> D[Instructions and key mapping]
    D --> E[Practice: 12 trials with feedback]
    E --> F[Practice summary]
    F -->|R| E
    F -->|Enter| G[Main experiment: 4 blocks]
    G --> H{More blocks?}
    H -->|Yes| I[Self-paced break]
    I --> G
    H -->|No| J[Thank-you screen]
    J --> K[Exit]
```

Escape, window-close, and fatal-error paths can interrupt the flow as described in
Section 3.5 and Section 8. No data are collected before the researcher-supplied consent
acknowledgement and participant code have been completed.

### 3.2 Screen requirements

| Screen | Required content and behaviour |
|---|---|
| Consent | Researcher-supplied plain-text consent information, word-wrapped. The participant must scroll or page through it if needed and explicitly confirm. Confirmation time is stored in metadata. |
| Participant code | Text input accepting 1–32 characters from `A–Z`, `a–z`, `0–9`, `_`, and `-`. The screen states that the code must be pseudonymous and must not contain a name or other direct identifier. `Enter` continues when valid. |
| Instructions | Explains the ink-colour task, speed/accuracy priority, and response mapping with coloured key labels. Includes one incongruent example and its correct key. Keyboard-only navigation. |
| Practice trials | Fixation, stimulus, and correctness feedback as specified in Section 3.3. |
| Practice summary | Shows accuracy only, plus `R` to repeat and `Enter` to continue. No performance norm or interpretation is shown. |
| Break | Shows block progress and a short reminder of the task/keys; waits indefinitely for `Space` or `Enter`. |
| Main trials | Only fixation, stimulus, and blank inter-trial display. No progress bar, key legend, or feedback. |
| Completion | Thanks the participant, confirms that data were saved, shows the session ID, and waits for `Enter` to exit. No performance summary is shown. |
| Abort confirmation | Modal dialog: `Abort this session? Y / N`. |
| Error | Plain-language error message and, where safe, the data path. No stack trace is shown to participants. |

Display rules:

- The logical layout is 1280 × 720 pixels at 16:9.
- Windowed mode uses that logical size. Fullscreen mode scales the logical canvas to the
  display with aspect-preserving letterboxing and black bars.
- Background is `#1B1B1B`; instructions use high-contrast off-white text.
- Stimulus text is centered and rendered at 96 px in the logical canvas with a bundled bold
  font. Instruction text is approximately 30 px.
- The mouse cursor is hidden during the experiment. Mouse input is ignored.
- The window caption includes the task name and application version.
- No animations, flashing, or other timed visual effects are used.

### 3.3 Trial timing

| Event | Default duration | Notes |
|---|---:|---|
| Fixation cross `+` | 500 ms | Centered; white |
| Stimulus | Until response, max 2000 ms | Word replaces fixation |
| Practice feedback | 750 ms | `Correct`, `Incorrect`, or `Too slow` |
| Inter-trial blank | 500 ms | Blank background |
| Break | Self-paced | No timeout |
| Practice summary / instructions | Self-paced | No timeout |

Practice trial sequence: fixation → stimulus → feedback → blank interval.

Main trial sequence: fixation → stimulus → blank interval.

Additional timing requirements:

- After a valid response or timeout, the stimulus must disappear on the next rendered frame.
- A response is accepted only if it occurs after stimulus onset and before the response
  deadline. Input during fixation, feedback, or the inter-trial interval is ignored.
- Pending key events must be cleared immediately before stimulus onset so that a keypress made
  during fixation cannot be attributed to the new trial.
- Timers use a monotonic clock, not wall-clock time or frame counting.
- Stimulus onset is recorded immediately after the frame displaying the stimulus is presented.
- Response time is the difference between recorded stimulus onset and the timestamp captured
  when the accepted keydown event is read by the application.
- Fixed durations are implemented as display deadlines, not as blocking sleeps, so the event
  loop remains responsive.
- The frame-rate target is 60 FPS. The application records the display's reported refresh rate
  and the longest frame gap during each stimulus. Trials with a frame gap above the configured
  warning threshold (default 50 ms) are marked `timing_flagged`.
- Timing precision is limited by the display, compositor, and SDL event loop. This
  implementation is suitable for reaction-time differences on the order of tens of
  milliseconds but is not a photodiode-validated timing system. Fullscreen mode is recommended
  for actual data collection.

### 3.4 Input handling

- Only `D`, `F`, `J`, and `K` are valid responses during the stimulus window.
- The first valid keydown in a trial is recorded; subsequent keypresses in the same trial are
  ignored.
- OS key-repeat is disabled for the duration of the application.
- Unmapped keys are ignored and do not create a response record.
- `Escape` opens the abort confirmation dialog. It does not immediately terminate the session.
- Closing the window via the window manager opens the same confirmation dialog.
- If the participant cancels an abort during an active trial, the interrupted trial is not
  recorded and the trial restarts from its fixation period.
- If the participant confirms an abort, the session ends without recording the incomplete
  trial, metadata is updated to `aborted`, and all completed trial rows remain on disk.
- There is no mid-block pause or resume. Breaks are the supported pause points.

### 3.5 Abort and recovery

- All completed trials are persisted incrementally.
- Aborting never deletes or rewrites prior trial rows.
- If an abort occurs before the session file is created, no session file is produced.
- Abrupt process termination can leave metadata marked `in_progress`; the CSV up to the last
  flushed trial remains readable.
- The application must never overwrite an existing session file.

## 4. Functional requirements

| ID | Requirement | Priority |
|---|---|---|
| F-01 | The application loads and validates configuration before allowing a session to start. | Must |
| F-02 | The consent screen must be acknowledged before participant-code entry and before any session data are written. | Must |
| F-03 | The participant code must be validated, pseudonymous, and required. | Must |
| F-04 | The application generates a balanced, reproducible practice and main schedule. | Must |
| F-05 | The full session flow (consent, code, instructions, practice, main, breaks, completion) must work without developer intervention. | Must |
| F-06 | Responses must be captured, scored, timed out, and recorded as specified. | Must |
| F-07 | Practice feedback and optional practice repetition must work; main trials must have no feedback. | Must |
| F-08 | Escape and window-close must require confirmation and must preserve completed data. | Must |
| F-09 | Each session must write one CSV and one JSON sidecar with the specified schema. | Must |
| F-10 | A fixed seed plus fixed configuration must reproduce the same stimulus order. | Must |
| F-11 | Runtime and configuration failures must be reported clearly and must not silently continue a session with invalid data. | Must |
| F-12 | The application must run entirely offline. | Must |
| F-13 | The application must support windowed and fullscreen modes. | Should |
| F-14 | The application may support a command-line `--participant-id` prefill and `--seed` override for supervised or test runs. | Should |

## 5. Configuration

Configuration is a TOML file loaded with Python's standard-library `tomllib`. A default file
is shipped with the application. Command-line options override selected values.

```toml
[experiment]
protocol_version = "1.0.0"
repetitions_per_cell = 8
trials_per_block = 24
allow_practice_repeats = true
consent_file = "../consent/default.txt"

[timing]
fixation_ms = 500
response_window_ms = 2000
feedback_ms = 750
inter_trial_ms = 500
frame_gap_warning_ms = 50

[display]
fullscreen = false
background = "#1B1B1B"
font = "../assets/fonts/DejaVuSans-Bold.ttf"
stimulus_font_px = 96
text_font_px = 30

[data]
directory = "../data"
```

Rules:

- A cell is one ink colour × congruency condition combination. The main trial count is
  `4 × 3 × repetitions_per_cell`.
- `trials_per_block` must be a positive divisor of the main trial count.
- Timing values must be positive integers; `frame_gap_warning_ms` must be greater than zero.
- The font file and consent file must exist and be readable.
- Relative paths in a configuration file are resolved relative to that file's directory.
- The colour set, key mapping, and neutral token are fixed design constants in v1 and are not
  configurable. This keeps the protocol comparable across sessions.
- The effective configuration, its SHA-256 hash, and all command-line overrides are recorded in
  session metadata.
- Invalid configuration stops startup with a clear terminal and/or GUI error. A session is not
  created.
- Supported command-line options are expected to include `--config`, `--data-dir`,
  `--participant-id`, `--fullscreen/--windowed`, and `--seed`.

## 6. Data and privacy

### 6.1 Files and naming

Each session writes two files into the configured data directory:

```text
data/
  P001_20261209T091500Z_7f3a2c1b.csv
  P001_20261209T091500Z_7f3a2c1b.json
```

- The participant code is sanitised by the same validation applied during entry, so it is
  file-safe.
- The session ID is a UTC timestamp plus a short random suffix.
- Files are opened in exclusive-create mode. An existing filename is never overwritten.
- The data directory is created if missing.
- The `data/` directory must be excluded from version control during implementation.

### 6.2 Trial CSV

Encoding: UTF-8 without BOM, comma-delimited, one header row, one row per completed trial or
timeout. Practice and main trials share the file.

| Column | Type | Description |
|---|---|---|
| `session_id` | string | Session identifier, repeated on every row |
| `participant_id` | string | Pseudonymous participant code |
| `protocol_version` | string | Experimental protocol version |
| `phase` | enum | `practice` or `main` |
| `practice_run` | integer / blank | 1-based practice run; blank for main |
| `block_index` | integer | 1–4 for main; 0 for practice |
| `trial_index` | integer | 1-based within the phase run: 1–12 practice, 1–96 main |
| `trial_index_in_block` | integer | 1-based within the current block |
| `condition` | enum | `congruent`, `incongruent`, or `neutral` |
| `word` | string | `RED`, `GREEN`, `BLUE`, `YELLOW`, or `XXXX` |
| `ink_color` | string | `red`, `green`, `blue`, or `yellow` |
| `correct_key` | string | `D`, `F`, `J`, or `K` |
| `response_key` | string / blank | Accepted key, or blank for timeout |
| `response_color` | string / blank | Colour implied by the response key, or blank |
| `is_correct` | 0/1 / blank | Blank only for a timeout |
| `timed_out` | 0/1 | 1 when no valid response occurred before the deadline |
| `rt_ms` | number / blank | Onset-to-keypress in milliseconds, 3 decimal places; blank for timeout |
| `stimulus_onset_utc` | ISO 8601 string | UTC onset time with milliseconds |
| `stimulus_onset_monotonic_ns` | integer | Monotonic clock timestamp at onset |
| `response_monotonic_ns` | integer / blank | Monotonic timestamp of accepted keypress |
| `frame_gap_max_ms` | number | Longest frame gap observed during the stimulus interval |
| `timing_flagged` | 0/1 | 1 when `frame_gap_max_ms` exceeds the configured threshold |

Rules:

- Incorrect responses are recorded with their RT and `is_correct=0`.
- Timeouts have no key or RT and `is_correct` blank.
- No trial row is written until the trial has ended through response or timeout.
- Practice repeats reuse `trial_index` 1–12 with a new `practice_run`.
- CSV values are produced with a standard CSV writer so participant codes and future free-text
  fields are quoted correctly.
- The header order above is stable.

### 6.3 Session metadata JSON

The sidecar records at least:

```json
{
  "schema_version": "1.0",
  "session_id": "P001_20261209T091500Z_7f3a2c1b",
  "participant_id": "P001",
  "protocol_version": "1.0.0",
  "app_version": "0.1.0",
  "status": "completed",
  "created_at_utc": "2026-12-09T09:15:00.123Z",
  "started_at_utc": "2026-12-09T09:15:10.456Z",
  "ended_at_utc": "2026-12-09T09:22:41.789Z",
  "consent": {
    "confirmed": true,
    "confirmed_at_utc": "2026-12-09T09:15:01.001Z"
  },
  "response_mapping": {
    "red": "D",
    "green": "F",
    "blue": "J",
    "yellow": "K"
  },
  "randomization": {
    "seed": 1234567890123456789,
    "constraints": "no immediate exact repeat; max run of 3 same ink colour"
  },
  "practice_runs": 1,
  "counts": {
    "practice_rows": 12,
    "main_rows_planned": 96,
    "main_rows_completed": 96,
    "timing_flagged_trials": 0
  },
  "configuration": {
    "path": "/absolute/path/to/experiment.toml",
    "sha256": "…",
    "effective": {}
  },
  "environment": {
    "os": "…",
    "python": "…",
    "pygame": "…",
    "sdl": "…",
    "display_driver": "…",
    "window_size": [1280, 720],
    "display_size": [1920, 1080],
    "refresh_rate_hz": 60,
    "session_monotonic_start_ns": 0
  }
}
```

- `status` is one of `in_progress`, `completed`, `aborted`, or `error`.
- Metadata is written when the session starts and rewritten atomically on completion, abort,
  or fatal error.
- The effective configuration snapshot must not contain secrets. No secrets are expected in
  this application.
- The environment block is informational; missing optional display values may be `null`.

### 6.4 Durability and error handling

- The CSV header and `in_progress` metadata are written before the first trial.
- After each completed trial, the CSV row is written and flushed to the operating system.
- The CSV is `fsync`-ed after each block and at session end to limit synchronous disk activity
  during trials.
- Background metadata updates use a temporary file plus atomic replace.
- If a disk write fails, the application must stop presenting trials, preserve the last
  successful data, show an error, and attempt to mark the session as `error`.
- No raw keystrokes beyond accepted experimental responses are logged.

### 6.5 Privacy

- Participant codes are pseudonymous. The interface instructs researchers/participants not to
  enter names, email addresses, or other direct identifiers.
- Data stay on the local machine. The application makes no network requests.
- Consent text must be supplied or approved by the researcher and must be consistent with the
  applicable ethics approval.
- Retention, access control, and deletion are the researcher's responsibility and are outside
  the application.

## 7. Architecture

### 7.1 Planned components

| Component | Responsibility |
|---|---|
| `__main__.py` | CLI argument parsing and application bootstrap |
| `config.py` | TOML loading, validation, path resolution, effective-config hashing |
| `design.py` | Fixed colours, words, keys, conditions, timing constants, and dataclasses |
| `schedule.py` | Balanced trial generation, constrained shuffling, schedule validation |
| `timing.py` | Monotonic clock abstraction, display deadlines, frame-gap measurement |
| `ui.py` | Logical canvas, scaling, text wrapping/paging, screens, feedback overlays |
| `storage.py` | Session directory creation, CSV writer, metadata sidecar, logging |
| `app.py` | Pygame event loop, application state machine, session orchestration |
| `states.py` | Explicit screen/trial states and transitions, if separation improves testability |

Planned supporting files:

```text
pyproject.toml
config/default.toml
consent/default.txt
assets/fonts/DejaVuSans-Bold.ttf
src/stroop/
tests/
docs/
data/            # created at runtime; git-ignored
```

### 7.2 Design principles

- Keep experimental design data (`Trial`, response mapping, schedule) independent of Pygame.
- Keep timing and storage interfaces injectable so tests can use a fake clock and temporary
  directory without opening a real display.
- Pre-render static text and all stimulus/colour combinations at startup, so trial frames do
  no font layout or file I/O.
- Use an explicit finite state machine rather than nested loops and ad-hoc flags.
- Record actual events rather than recomputing them from planned timing.
- Do not perform network access or background downloads.

### 7.3 Dependencies

- Python 3.11 or newer (for `tomllib`).
- `pygame` 2.5 or newer, below version 3.
- Development-only: `pytest`, `ruff`.
- Bundled DejaVu Sans Bold font and its licence.

No runtime data-analysis dependencies are required.

## 8. Error handling

| Failure | Required behaviour |
|---|---|
| Missing or invalid configuration | Report the file and validation problem; do not start a session; exit non-zero |
| Missing font or consent file | Report the exact path; do not start a trial |
| Display mode cannot be created | Report the requested mode and exit; no partial data file |
| Disk write failure | Stop the session, preserve prior output, show an error, attempt to mark metadata `error` |
| Unexpected exception during a session | Log the traceback locally, show a plain-language error, attempt metadata update, exit non-zero |
| Window close or Escape | Show abort confirmation; only exit after confirmation |
| Refresh-rate API unavailable | Continue; record `null` and rely on measured frame gaps |
| Schedule constraints fail | Abort startup or block generation with a clear internal error; never silently weaken balance |

Logs may contain technical details and timestamps but must not include direct participant
identifiers. Participant codes may appear where necessary for troubleshooting local data.

## 9. Non-functional requirements

| ID | Requirement |
|---|---|
| N-01 | The application must run offline on Windows, macOS, and Linux with Python 3.11+. |
| N-02 | A normal 1280 × 720 session should sustain 60 FPS on typical office hardware. |
| N-03 | Startup, including config validation and font loading, should complete in under 3 seconds on the target machine. |
| N-04 | No trial frame may perform avoidable font rendering, file I/O, or unbounded work. |
| N-05 | Existing session files must never be overwritten. |
| N-06 | The code base must include type hints, automated tests, and a repeatable lint/test command. |
| N-07 | The experiment must not depend on network access, cloud services, or user-installed fonts. |
| N-08 | Timing limitations must be documented; the application must not claim hardware-level timing precision. |
| N-09 | The interface must not require mouse input or an on-screen keyboard. |
| N-10 | The application must remain usable at the display's native fullscreen resolution through aspect-preserving scaling. |

## 10. Verification overview

Verification combines:

- Unit tests for configuration, schedule balance, randomization constraints, response scoring,
  and storage.
- Headless integration tests with a fake clock and scripted responses covering complete,
  abort, timeout, and error flows.
- Manual checks of display scaling, fullscreen, fonts, keyboard handling, breaks, and abort
  confirmation.
- A small pilot with representative users to check instructions, duration, and comprehension.

The detailed test matrix and acceptance steps are in the [project plan](PROJECT_PLAN.md).

## 11. Acceptance criteria

The baseline implementation is accepted when all of the following are true:

- [ ] **AC-01:** A valid config starts the application; an invalid config produces a clear
  error and no session file.
- [ ] **AC-02:** A complete session runs consent, participant code, instructions, 12 practice
  trials, four 24-trial main blocks, breaks, and completion without developer intervention.
- [ ] **AC-03:** Practice shows correctness feedback, allows an optional repeat, and records
  each practice run separately.
- [ ] **AC-04:** Main trials show no correctness feedback or key legend, and every block
  contains the planned number of trials.
- [ ] **AC-05:** The generated main schedule has 32 trials per condition, 24 per ink colour,
  each word in 8 congruent and 8 incongruent trials, no invalid incongruent pair, and honours
  the randomization constraints.
- [ ] **AC-06:** Correct, incorrect, and timed-out trials are scored correctly, with RTs
  recorded for responses and blank RTs for timeouts.
- [ ] **AC-07:** Keypresses during fixation, feedback, and inter-trial intervals do not become
  current-trial responses.
- [ ] **AC-08:** Aborting preserves all completed rows and marks metadata `aborted`; cancelling
  abort during a trial restarts that trial without a partial row.
- [ ] **AC-09:** Each session writes exactly one schema-conformant CSV and one metadata JSON,
  with no overwrite of an existing session.
- [ ] **AC-10:** Repeating generation with the same seed and config produces the same practice
  and main stimulus sequences.
- [ ] **AC-11:** The application runs offline using only bundled assets.
- [ ] **AC-12:** Automated tests and the manual QA checklist pass, and a pilot session yields
  data that can be opened and summarised without schema errors.

## 12. Known limitations and risks

- RT precision is limited by display refresh, compositor latency, and the SDL event loop.
  Hardware timing validation is not included.
- Monitor colour calibration, luminance, viewing distance, and visual angle are not controlled.
- Red–green colour-vision deficiency can make the four-colour task difficult or impossible.
  No screening or alternative palette is included in v1.
- The fixed response mapping is not counterbalanced across participants. Equal condition cell
  counts reduce, but do not eliminate, mapping-related variance.
- Keyboard hardware and operating-system key handling can add variable latency.
- The four colour words have different lengths, and the neutral string differs visually from a
  word. This is accepted for the baseline design.
- The application is not suitable for unsupervised remote data collection without additional
  checks, consent handling, and data-security measures.
- Pygame is not a general-purpose GUI toolkit; accessibility and text-entry features are
  limited compared with native GUI frameworks.

## 13. Decisions to confirm before implementation

1. Approve the four colours, English uppercase words, neutral `XXXX`, and the fixed `D/F/J/K`
   mapping.
2. Approve the three-condition design, 96 main trials, and four blocks of 24.
3. Approve the timing defaults: 500 ms fixation, 2000 ms response window, 750 ms practice
   feedback, and 500 ms blank interval.
4. Confirm whether the neutral condition is scientifically required or whether congruent vs
   incongruent only is preferable.
5. Confirm whether fixed key mapping is acceptable or whether counterbalancing by participant
   is required.
6. Supply the consent text and confirm the data-retention/privacy requirements.
7. Confirm that frame-level timing is sufficient, or define the external timing validation
   required for the study.
8. Confirm that participant codes, rather than demographic questionnaires, provide the needed
   session metadata.

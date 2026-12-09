# Stroop Task Experiment — Project Plan

| Field | Value |
|---|---|
| Status | Draft for review |
| Version | 0.1 |
| Date | 2026-12-09 |
| Related specification | [Software specification](SPECIFICATION.md) |
| Deliverable | Pilot-ready v1.0 of the local Pygame Stroop experiment |

## 1. Objective

Deliver a reproducible, locally administered colour-word Stroop experiment that a researcher
can run without developer support. The release must present the task correctly, capture
keyboard responses and response times, survive interruptions without losing completed data,
and produce analysis-ready CSV/JSON files.

The project succeeds when:

- A participant can complete the full protocol in one session.
- The trial schedule matches the approved experimental design exactly.
- Every completed trial is scored and persisted correctly.
- The application behaves predictably under abort, timeout, and error conditions.
- Pilot data pass a documented schema and quality check.
- The experiment can be rerun with the same seed and configuration.

This plan assumes one developer working with a scientific owner/researcher. Estimates are
indicative and exclude recruitment of participants.

## 2. Planning assumptions

- The repository is currently an empty scaffold; no application code has been committed.
- Python 3.11+ and Pygame 2.5+ are acceptable runtime dependencies.
- The primary deployment target is a Windows lab PC; macOS/Linux support is best effort and
  covered by basic smoke tests.
- The application is local and offline. There is no server, account system, or database.
- The researcher supplies or approves the consent text and the participant-code policy.
- The protocol defaults in the specification are acceptable unless sign-off changes them.
- One full session should take under roughly 15 minutes including setup, breaks, and exit.
- Three to five pilot participants are available before release.
- A packaged `.exe` is not required for v1.0 unless requested later.

## 3. Scope baseline

### 3.1 Must have for v1.0

- Pygame application with logical 1280 × 720 canvas, windowed/fullscreen support.
- Consent, participant-code entry, instructions, practice, main experiment, breaks, completion.
- Four colours × three conditions, 96 main trials, 12 practice trials.
- Fixed `D/F/J/K` mapping and neutral `XXXX` condition.
- Practice feedback and optional practice repetition.
- Keyboard response capture, timeout handling, and no feedback during main trials.
- Reproducible constrained randomization and recorded seed.
- CSV trial data plus JSON session metadata.
- Abort confirmation, incremental persistence, write-error handling, and no file overwrites.
- Unit and headless integration tests; manual QA; pilot.

### 3.2 Should have for v1.0

- Command-line prefill of participant ID and seed.
- Environment/display metadata for quality control.
- Per-trial frame-gap flagging.
- Concise operator notes in the repository README.
- Bundled font and consent template.

### 3.3 Deferred

- Counterbalanced response mappings across participants.
- Voice/button-box response modes.
- Configurable languages, colour palettes, or neutral stimuli.
- Remote or web participation.
- Automatic data analysis or dashboards.
- High-speed-camera/photodiode validation.
- Installer or PyInstaller packaging.
- Adaptive practice or participant screening.
- Central data storage or upload.

## 4. Delivery approach

Use vertical slices, not a UI-first or domain-only build:

1. Create a walking skeleton that launches, displays one screen, runs a tiny trial loop, and
   writes a valid CSV row.
2. Add the real balanced schedule and full screen flow.
3. Add timing, scoring, breaks, feedback, and abort behavior.
4. Harden persistence, metadata, errors, and tests.
5. Pilot, fix, freeze the protocol, and release.

This order de-risks the end-to-end path early. Visual polish and content copy can overlap with
the core engine once the walking skeleton is stable.

## 5. Milestones

| Milestone | Indicative effort | Outcome | Exit criteria |
|---|---:|---|---|
| **M0 — Protocol locked** | 0.5 day | Scientific defaults and open decisions approved | Specification §13 resolved; consent text obtained; target machine identified |
| **M1 — Walking skeleton** | 1.5 days | App launches and completes a tiny trial loop | Window opens; config loads; a 4-trial test schedule can be completed; one valid CSV row and metadata file are written |
| **M2 — Full experimental flow** | 2 days | Real practice and main protocol work end to end | 12 practice + 96 main trials; breaks; feedback; timeouts; all M2 tests pass |
| **M3 — Data and resilience** | 1 day | Sessions are safe and analysis-ready | Sidecar metadata, abort confirmation, unique filenames, seed and environment recorded, write failures stop safely |
| **M4 — QA ready** | 1.5 days | Automated and manual verification complete | Unit/integration tests pass; acceptance checklist passes; operator notes written |
| **M5 — Pilot and release** | 1.5 days | Pilot feedback incorporated and v1.0 frozen | 3–5 pilot sessions; data validate; no open P0/P1 defects; version tagged |

Indicative base effort is approximately **8 developer-days**, with phase-level ranges giving
**8–10 developer-days**. A planning budget of **10–12 focused developer-days** includes
contingency. Calendar duration is likely 2–3 weeks once pilot scheduling and review are
included.

## 6. Work breakdown

### Phase 0 — Decisions, scaffold, and assets

Estimated: 0.5–1 day.

- Review and approve [specification defaults](SPECIFICATION.md#13-decisions-to-confirm-before-implementation).
- Record the final protocol version and any deviations from the baseline.
- Create `pyproject.toml`, `src/stroop/`, `tests/`, `config/`, `consent/`, and `assets/`.
- Configure Python 3.11+, Pygame, pytest, and ruff.
- Add the bundled font and its licence; add a placeholder consent document for review.
- Add `data/` to `.gitignore`.
- Confirm the target machine, display, Python, and Pygame versions.
- Implement the minimal launch/window/smoke path.

Exit: `python -m stroop` launches a window, loads configuration, and reports version and
configuration errors clearly; the test runner and linter are usable.

### Phase 1 — Domain model, configuration, and schedule

Estimated: 1 day.

- Define colour, condition, trial, response, and session dataclasses.
- Implement TOML configuration loading, validation, path resolution, and effective-config
  hashing.
- Generate the balanced 96-trial main set and 12-trial practice set.
- Implement constrained randomization and schedule validation.
- Implement seed handling and schedule reproducibility.
- Add unit/property tests for counts, congruency validity, word balance, pair coverage,
  constraints, and determinism.

Exit: schedule tests prove the specification's balance requirements across many seeds; invalid
configuration is rejected before a session starts.

### Phase 2 — Application shell and walking skeleton

Estimated: 1.5 days.

- Initialize Pygame, the logical canvas, scaling, fonts, colours, and cursor handling.
- Implement reusable UI primitives: wrapped text, paged consent view, key prompts, modal
  overlay, and screen drawing.
- Implement explicit states for consent, participant code, instructions, trial phases, break,
  and completion.
- Add a fake clock/timer abstraction suitable for headless tests.
- Create the session storage skeleton and write one valid CSV row.
- Implement event handling and the abort-confirmation modal.

Exit: a short scripted session completes end to end, produces schema-valid files, and can be
driven in a headless integration test with a fake clock.

### Phase 3 — Full experimental flow and timing

Estimated: 1.5–2 days.

- Implement the 12 practice trials, correctness feedback, accuracy summary, and optional repeat.
- Implement four main blocks with self-paced breaks.
- Implement fixation, stimulus onset, response deadline, feedback, and inter-trial deadlines
  using a monotonic clock.
- Clear pending key events before stimulus onset; ignore input outside the response window.
- Score responses and timeouts; record RTs and frame-gap measurements.
- Hide the key legend during main trials; add the instructional example and key-mapping screen.
- Ensure no correctness feedback is shown in main trials.

Exit: a complete real session can be run manually with all 108 baseline rows and no timing or
input-routing defects observed.

### Phase 4 — Persistence, metadata, and resilience

Estimated: 1 day.

- Finalise session naming and exclusive file creation.
- Implement incremental CSV writes, flushing, and block/end `fsync`.
- Write and atomically update the metadata sidecar, including consent time, seed, mapping,
  effective config, environment, counts, and status.
- Implement abort/close handling for every screen and trial phase.
- Ensure interrupted trials produce no row; cancelled aborts restart the current trial cleanly.
- Implement clear fatal-error handling and logging.
- Verify no session file is overwritten.

Exit: abort, window-close, and simulated write-error tests preserve completed data and leave
consistent metadata.

### Phase 5 — Verification, QA, and operator documentation

Estimated: 1.5 days.

- Complete unit tests and headless integration tests.
- Run schedule audits with fixed and random seeds.
- Add tests for response scoring, timeout behavior, input gating, file naming, CSV schema, and
  metadata status transitions.
- Run manual checks on windowed/fullscreen modes, 16:9 and non-16:9 displays, scaling, fonts,
  practice repetition, abort confirmation, and keyboard edge cases.
- Measure frame gaps and startup time on the target machine.
- Run ruff and the full test suite.
- Write a concise operator README: install, launch, run a session, data location, abort
  behavior, and known limitations.
- Confirm the acceptance checklist in the specification.

Exit: all automated tests pass; the manual QA checklist is signed off; no P0/P1 defect remains.

### Phase 6 — Pilot, protocol freeze, and v1.0 release

Estimated: 1–2 days.

- Run one internal dry session with a team member, then 3–5 pilot participants.
- Observe instructions comprehension, practice performance, completion time, and interruptions.
- Validate every pilot CSV/JSON pair against the documented schema.
- Check that RT distributions, accuracy, and condition counts are plausible.
- Triage feedback by severity.
- Fix protocol-critical usability or data issues and rerun a focused regression session.
- Freeze protocol version and configuration for collection.
- Write release notes and tag v1.0.0.

Exit: pilot data are analysable; acceptance criteria remain satisfied; the exact release
configuration and version are archived.

## 7. Dependencies and critical path

| Dependency | Needed by | Consequence if late |
|---|---|---|
| Protocol sign-off (timing, conditions, key mapping, trial counts) | Phase 1 | Schedule and UI cannot be finalised |
| Approved consent text and privacy policy | Phase 2 | Consent screen cannot be completed |
| Bundled font and licence | Phase 2 | Inconsistent typography; cannot meet offline requirement |
| Target PC/display access | Phase 3 QA | Timing and fullscreen behavior unverified |
| Final data schema agreement | Phase 4 | Rework of storage, metadata, and analysis |
| Pilot participants | Phase 6 | Release delayed without usability/data validation |
| Researcher review of pilot results | Phase 6 | Protocol freeze cannot be signed off |

Critical path:

`M0 protocol sign-off → Phase 1 schedule → Phase 3 trial engine → Phase 4 persistence →
Phase 5 QA → Phase 6 pilot/release`

UI copy and visual polish can proceed in parallel with schedule and storage work once the
walking skeleton exists. Data-analysis scripts are not on the critical path for v1.0.

## 8. Test and quality strategy

### 8.1 Automated tests

| Area | Key checks |
|---|---|
| Configuration | Valid TOML loads; defaults apply; CLI overrides; missing files, bad types, and invalid block sizes fail clearly; config hash is stable |
| Schedule | 96/12 counts; 32 per condition; 24 per colour; 8 congruent/8 incongruent per word; all 12 incongruent pairs covered; constraints hold; same seed reproduces identical order |
| Scoring | Correct/incorrect keys map correctly; timeouts have blank RT; response colour is derived correctly |
| Input gating | Fixation/feedback/ITI keypresses ignored; first valid response wins; key repeat disabled |
| State machine | Consent → code → instructions → practice → summary → main → break → completion; abort from each major state |
| Storage | Exact CSV header/order; CSV quoting; unique filenames; atomic metadata writes; status transitions; no overwrite |
| Integration | Headless complete session, practice repeat, timeout, abort/cancel, write failure, invalid config |
| Timing | Fake-clock deadlines; measured onset/response fields; frame-gap flag logic; no negative RTs |

Tooling gate:

```text
pytest
ruff check .
ruff format --check .
```

Use a temporary data directory and fake clock for tests. Avoid tests that depend on real
sleeps or an interactive display.

### 8.2 Manual QA checklist

- Launch in windowed and fullscreen modes.
- Confirm legibility and centering at 1280 × 720, native 16:9, and a non-16:9 display.
- Confirm no key legend appears during main trials.
- Confirm the instruction example and mapping are correct.
- Complete practice correctly; repeat practice; continue.
- Confirm feedback appears only in practice.
- Press keys during fixation and ITI; verify they do not affect the next trial.
- Press an unmapped key and multiple keys within one trial.
- Allow at least one timeout.
- Cancel an abort during a trial and confirm the trial restarts cleanly.
- Confirm abort and window-close preservation of completed rows.
- Complete all four blocks and breaks; confirm row count and block numbering.
- Open CSV and JSON with standard tools; verify schema and metadata.
- Confirm the application makes no network requests and needs no non-bundled assets.
- Note startup time, frame-gap flags, and any visual stalls on the target machine.

### 8.3 Pilot protocol

- Run at least one internal dry session before recruiting pilot participants.
- Recruit 3–5 participants with the approved consent process.
- Observe and time the full session; record questions and points of confusion.
- Verify all pilot files, counts, and condition distributions.
- Compare observed accuracy/RT patterns with the expected Stroop effect as a sanity check, not
  as a formal analysis.
- Collect feedback on instructions, break pacing, key mapping, and perceived duration.
- Triage defects:
  - **P0:** wrong scoring, data loss/corruption, protocol violation, privacy breach.
  - **P1:** broken session flow, timing/input bug, unusable UI.
  - **P2:** cosmetic or documentation issue.
- Release criterion: no open P0/P1 defects and all acceptance criteria still pass.

## 9. Risk register

| Risk | Likelihood | Impact | Mitigation / contingency |
|---|---|---|---|
| Display/compositor timing adds jitter or latency | Medium | High for RT conclusions | Use monotonic deadlines, fullscreen for collection, record frame gaps, document limits; add hardware validation only if required |
| Schedule balance or randomization bug | Medium | High | Validate generated schedules against invariant tests; inspect fixed-seed schedules; fail closed rather than relax constraints |
| Data loss on abort or crash | Low | High | Exclusive files, incremental flush, metadata status, abort tests; researcher backs up data directory after sessions |
| Consent/privacy requirements missed | Medium | High | Researcher reviews consent text; pseudonymous IDs only; local storage; no raw keystroke logging |
| Font or display scaling inconsistency | Medium | Medium | Bundle font; logical canvas and letterboxing; visual QA on target hardware |
| Pygame version/OS incompatibility | Low | Medium | Pin supported versions; smoke test on target OS; no runtime downloads |
| Input latency from keyboard/OS | Medium | Medium | Use wired standard keyboard during collection; document; test target setup |
| Practice too short for mapping acquisition | Medium | Medium | Pilot instructions and practice; optional repeat already included |
| Scope creep into online/analysis features | High | Medium | Maintain the deferred list; separate any new feature into a follow-up release |
| Pilot delay | Medium | Low/Medium | Start recruitment during Phase 4; keep a release buffer |
| Red–green colour-vision limitation | Medium | Medium | Document as exclusion/screening requirement; do not claim universal accessibility |

## 10. Definition of done

v1.0 is done when:

- All Must functional requirements in the specification are implemented.
- The accepted schedule invariants are enforced by tests.
- A full session collects 12 practice rows and 96 main rows (plus any practice repeats).
- Abort, window-close, timeout, invalid input, and write-failure behavior match the
  specification.
- The CSV/JSON pair validates against the documented schema and opens in common analysis tools.
- Automated tests and lint checks pass.
- The manual QA checklist is completed on the target machine.
- A pilot has been run, feedback triaged, and no P0/P1 defects remain.
- The operator README explains installation, launch, session handling, data location, and
  timing limitations.
- The released protocol version, default config, seed policy, and asset versions are archived.
- The repository is tagged `v1.0.0` only after the protocol freeze.

## 11. Release checklist

- [ ] Protocol version and default configuration frozen.
- [ ] Consent text and privacy policy approved.
- [ ] Full dry session completed on the target PC.
- [ ] Practice and main schedule audits pass.
- [ ] All automated tests and lint checks pass.
- [ ] Acceptance criteria in the specification checked.
- [ ] Pilot sessions completed and data validated.
- [ ] Known limitations documented for the research team.
- [ ] Operator README complete.
- [ ] Data directory excluded from version control and a backup procedure agreed.
- [ ] Release tagged with the matching protocol and application versions.

## 12. Post-v1.0 backlog

- Counterbalanced or Latin-square response mappings.
- Configurable stimulus sets and additional languages.
- Alternative neutral conditions and matched word lengths.
- Voice-key or response-box support.
- Photodiode/hardware timing validation support.
- Automated session summary and exclusion-report script.
- PyInstaller one-folder build for lab machines.
- Colour-vision screening workflow.
- Secure remote participation.
- Central participant/session management and upload.
- Adaptive practice or performance-based progression.
- R/Python analysis templates and reproducible reports.

## 13. Immediate next actions

1. Review the specification, especially the eight decisions in §13.
2. Approve or change the trial counts, timing, neutral condition, mapping, and pilot target.
3. Supply the consent text and confirm the privacy/retention approach.
4. Confirm the target machine and installed Python/Pygame versions.
5. Begin Phase 0 by scaffolding the Python project and walking-skeleton launch path.
6. Schedule the internal dry run and 3–5 pilot sessions before protocol freeze.

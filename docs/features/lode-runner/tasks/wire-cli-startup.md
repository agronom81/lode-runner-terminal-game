---
id: "T8"
title: "Wire startup preflight and the gameplay adapter"
layer: "ports"
deps: ["T2", "T7"]
acs: ["AC-01", "AC-01a", "AC-02", "AC-02a", "AC-10", "AC-12"]
files_hint: ["terminal_runner/__main__.py", "terminal_runner/terminal.py", "tests/test_smoke.py"]
file: "docs/features/lode-runner/tasks/wire-cli-startup.md"
blocks: ["T9"]
owner: "Implementation lead"
estimate: "5h"
context_budget: "M"
status: "done"
step: "COMMIT"
---

# T8 — Wire startup preflight and the gameplay adapter

## Place in the sequence

- **Blocked by** [T2 — Author three original level maps](./author-original-levels.md), [T7 — Render and drive gameplay through curses](./drive-curses-gameplay.md).
- **Blocks** [T9 — Document how to launch, play, and verify](./document-launch-and-controls.md).
- **Wave 7** Start after the listed prerequisites.
- **Lane** Shares `terminal_runner/terminal.py` with T7. The shared files serialize these tasks.

## Why (user story)

> **As a** Player\
> **I want** to launch from the README and quit using the displayed control\
> **So that** I can play when I have a few minutes and return to my terminal.
>
> — `spec.md §4, US-01, verbatim` · [Full text](../spec.md#4-user-stories)

> **As a** Player\
> **I want** to advance through the three original levels and see a completion message\
> **So that** I know when I have finished the game.
>
> — `spec.md §4, US-06, verbatim` · [Full text](../spec.md#4-user-stories)

The documented CLI now opens the first prepared level, stops before curses on a startup failure, and restores the terminal on exit.

## Inlined context

> The release targets interactive terminals on macOS and Linux. Progress stays in the current session.
>
> — `spec.md §1, Committed approach, abridged` · [Full text](../spec.md#1-context)

> Handle launch and help, check terminal prerequisites, prepare the ordered level sequence before entering curses, and map startup errors to standard error and a nonzero exit code.
> Use `curses.wrapper`, map keystrokes to individual commands, measure elapsed active time, handle resize and quit, and render the game view.
>
> — `sad.md §5, terminal_runner/__main__.py, terminal_runner/terminal.py, abridged` · [Full text](../sad.md#5-building-block-view)

> Compatibility — One documented launch command works on macOS and Linux with Python 3.11, the minimum supported version — Play the full sequence from the README on macOS and Linux using Python 3.11.
>
> — `spec.md §6, Compatibility, abridged` · [Full text](../spec.md#6-non-functional-requirements)

> Check standard input and output for interactivity. Load and validate the full sequence before entering curses. Report the affected level and exit on bundle failure. Start the first attempt when the terminal is usable, and restore the terminal on exit.
>
> — `sad.md §6, Start, play, and quit, abridged` · [Full text](../sad.md#start-play-and-quit)

> **Chosen** — elapsed active time. The adapter forwards individual commands when read and wakes often enough to update during idle play. The rules process deadlines in chronological order. At equal timestamps they resolve empty-hole closures, guard escapes, the Player command, and active guard movements in that order. A fall or catch interrupts that sequence, and successful exit completion is evaluated after it. The adapter suspends gameplay while the terminal is too small and uses a fresh clock baseline when resuming. Elapsed active time preserves independent guard and hole periods and avoids quantizing movement to a simulation step.
>
> — `adr/0001-advance-gameplay-by-elapsed-active-time.md §Decision outcome, ADR-0001, verbatim` · [Full text](../adr/0001-advance-gameplay-by-elapsed-active-time.md#decision-outcome)

> **Chosen** — retain parsed definitions from preflight. The entry point passes the loader's complete validated result into the Session before entering curses. Advancing and retrying require no later filesystem reads or parsing.
>
> — `adr/0004-retain-preflighted-level-definitions.md §Decision outcome, ADR-0004, verbatim` · [Full text](../adr/0004-retain-preflighted-level-definitions.md#decision-outcome)

If a slice is insufficient or conflicts with the code, open its linked source and follow the full text.

## Data delta

No DB changes.

## API contract

> python3 -m terminal_runner starts an interactive session. -h and --help print usage to standard output with status 0 without a terminal. Non-interactive launches use standard error and status 1. An invalid bundle uses standard error, a nonzero status, and the affected filename-stem ID. q exits with status 0 and restores terminal settings. Unknown arguments return 2. Missing or failing curses returns 1 with a diagnostic.
>
> — `contracts/cli.md §Invocation and exit status, CLI behavior, abridged` · [Full text](../contracts/cli.md#invocation-and-exit-status)

## Acceptance criteria

### AC-01 (US-01) — happy path

> **Given** the Player has an interactive terminal of at least 80 columns by 24 rows and the documented prerequisites on macOS or Linux\
> **When** the Player runs the README launch command\
> **Then** the first level opens ready to play, and the Player can see the controls and quit back to a usable terminal.
>
> — `spec.md §5, AC-01, verbatim` · [Full text](../spec.md#5-acceptance-criteria)

### AC-01a (US-01) — edge case

> **Given** the Player is starting or playing a session in an interactive terminal\
> **When** the terminal is smaller than 80 columns by 24 rows at launch or after a resize\
> **Then** the game waits without advancing play or gameplay timers, shows the required size as space permits, and accepts `q` to quit. Once the terminal is large enough, the game starts or resumes the same attempt.
>
> — `spec.md §5, AC-01a, verbatim` · [Full text](../spec.md#5-acceptance-criteria)

### AC-02 (US-01) — error

> **Given** the Player is trying to launch without an interactive terminal\
> **When** the Player runs the documented command\
> **Then** the launch fails and a plain-language message explains that an interactive terminal is required.
>
> — `spec.md §5, AC-02, verbatim` · [Full text](../spec.md#5-acceptance-criteria)

### AC-02a (US-01) — error

> **Given** a bundled level is missing or contains an invalid map\
> **When** the Player runs the documented launch command\
> **Then** the game exits before play begins and reports a load failure that identifies the affected level.
>
> — `spec.md §5, AC-02a, verbatim` · [Full text](../spec.md#ac-02a-us-01--error)

> A valid bundled map is a rectangular UTF-8 grid containing exactly one Player start, exactly one exit, and at least one chest. Each grid cell uses one of these symbols.
>
> | Symbol | Map cell |
> |---|---|
> | `.` | Empty |
> | `#` | Solid floor |
> | `H` | Ladder |
> | `C` | Chest |
> | `E` | Exit |
> | `P` | Player start |
> | `G` | Guard start |
>
> Verify that the maps can be completed during playtesting.
>
> — `spec.md §5, AC-02a map validity and playtesting, verbatim` · [Full text](../spec.md#ac-02a-us-01--error)

### AC-10 (US-06) — authorization

> **Given** the Player previously reached a later level and quit that session\
> **When** the Player starts a new session\
> **Then** only the first level is available to play, and access to later levels requires completing the earlier levels in the new session.
>
> — `spec.md §5, AC-10, verbatim` · [Full text](../spec.md#5-acceptance-criteria)

### AC-12 (US-06) — happy path

> **Given** the Player has collected every chest in the third level\
> **When** the Player reaches its exit\
> **Then** the terminal shows that the sequence is complete, and the message stays visible until the Player presses `q` to return to a usable terminal.
>
> — `spec.md §5, AC-12, verbatim` · [Full text](../spec.md#5-acceptance-criteria)

## Checklist

- [ ] Preserve help, argument handling, and the interactive prerequisite. Preflight the bundle once, then pass a Session initializer over the retained definitions to the gameplay adapter. `terminal_runner/__main__.py`
- [ ] Switch the public launch to the gameplay adapter and remove the superseded scaffold loop in the same change. `terminal_runner/terminal.py`
- [ ] Exercise the normal command in a pseudoterminal and with redirected input. Cover invalid later-map failure before wrapper entry, initial controls, resize/quit, and terminal restoration. `tests/test_smoke.py`

## Edge cases

| Case | Behaviour |
|---|---|
| Help with redirected input or output | Print help and exit 0 without loading levels or entering curses. |
| Standard input or output is not interactive | Print the prerequisite to standard error and exit 1. |
| A later bundled map is invalid | Identify it on standard error and exit nonzero before curses. |
| Curses is missing or fails | Keep the startup diagnostic and exit status 1. |

## Definition of Done

- [ ] The test_help_without_a_terminal, test_noninteractive_launch_fails, test_invalid_later_level_fails_before_curses, and test_interactive_session_quits_with_q smoke cases pass through the entry point.
- [ ] The inlined constraints hold.
- [ ] `python3 -m compileall -q terminal_runner tests` and `python3 -m unittest discover -s tests` pass for the applicable checkout.

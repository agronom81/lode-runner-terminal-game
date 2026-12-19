---
id: "T9"
title: "Document how to launch, play, and verify"
layer: "docs"
deps: ["T8"]
acs: ["AC-01", "AC-01a", "AC-02", "AC-12"]
files_hint: ["README.md"]
file: "docs/features/lode-runner/tasks/document-launch-and-controls.md"
blocks: ["T10", "T11"]
owner: "Implementation lead"
estimate: "2h"
context_budget: "M"
status: "done"
step: "COMMIT"
---

# T9 — Document how to launch, play, and verify

## Place in the sequence

- **Blocked by** [T8 — Wire startup preflight and the gameplay adapter](./wire-cli-startup.md).
- **Blocks** [T10 — Record complete release playthroughs](./verify-release-playthroughs.md), [T11 — Measure input response and compare chase timing](./verify-gameplay-timing.md).
- **Wave 8** Start after the listed prerequisites.
- **Lane** Independent file set.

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

The README replaces the scaffold description with the actual prerequisites, controls, resize behavior, and completion flow.

## Inlined context

> It adds an ordered sequence of three original levels. The release targets interactive terminals on macOS and Linux. Players launch the game with one documented command from the project directory.
>
> — `spec.md §1, Committed approach, abridged` · [Full text](../spec.md#1-context)

> Terminal fit — Every bundled level is playable at 80 columns by 24 rows, with the map, status, and controls visible — Complete the sequence at that terminal size on both target platforms.
> Compatibility — One documented launch command works on macOS and Linux with Python 3.11, the minimum supported version — Play the full sequence from the README on macOS and Linux using Python 3.11.
>
> — `spec.md §6, Compatibility, Terminal fit, abridged` · [Full text](../spec.md#6-non-functional-requirements)

> q exits from gameplay, the size notice, and the completion display. An undersized terminal waits before play or pauses the same attempt until it fits again.
>
> — `sad.md §6, Start, play, and quit, abridged` · [Full text](../sad.md#start-play-and-quit)

> Keep the compile and unittest verification commands in the README. Playthroughs and input response measurements cover both target platforms.
>
> — `sad.md §10, Verification, abridged` · [Full text](../sad.md#10-quality-requirements)

If a slice is insufficient or conflicts with the code, open its linked source and follow the full text.

## Data delta

No DB changes.

## API contract

> Launch from the repository root with python3 -m terminal_runner on macOS or Linux using Python 3.11 or later with curses. Use --help for command-line usage. The game needs an interactive terminal of at least 80 columns by 24 rows to start.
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

### AC-12 (US-06) — happy path

> **Given** the Player has collected every chest in the third level\
> **When** the Player reaches its exit\
> **Then** the terminal shows that the sequence is complete, and the message stays visible until the Player presses `q` to return to a usable terminal.
>
> — `spec.md §5, AC-12, verbatim` · [Full text](../spec.md#5-acceptance-criteria)

## Checklist

- [ ] Describe the shipped game, exact key bindings from T7, minimum terminal size, pause and resume, chest and exit goals, retries, final completion, and q. `README.md`
- [ ] Keep the existing launch, help, compile, and unittest commands. Describe the verification checks that now run. `README.md`

## Edge cases

| Case | Behaviour |
|---|---|
| Terminal starts too small | The README tells the Player the minimum dimensions and how to resume or quit. |
| The sequence is complete | The README explains that the completion screen stays until q. |

## Definition of Done

- [ ] A README launch smoke check reproduces the documented command, controls, minimum size, and quit behavior, and the README verification commands pass.
- [ ] The inlined constraints hold.
- [ ] `python3 -m compileall -q terminal_runner tests` and `python3 -m unittest discover -s tests` pass for the applicable checkout.

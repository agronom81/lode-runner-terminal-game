---
id: "T10"
title: "Record complete release playthroughs"
layer: "tests"
deps: ["T9"]
acs: ["AC-01", "AC-01a", "AC-02a", "AC-09", "AC-11", "AC-12"]
files_hint: ["docs/features/lode-runner/playtest-results.md"]
file: "docs/features/lode-runner/tasks/verify-release-playthroughs.md"
blocks: []
owner: "Implementation lead"
estimate: "5h"
context_budget: "M"
status: "done"
step: "COMMIT"
---

# T10 — Record complete release playthroughs

## Place in the sequence

- **Blocked by** [T9 — Document how to launch, play, and verify](./document-launch-and-controls.md).
- **Blocks** None.
- **Wave 9** Start after the listed prerequisites.
- **Lane** Independent file set.

## Why (user story)

> **As a** Player\
> **I want** to launch from the README and quit using the displayed control\
> **So that** I can play when I have a few minutes and return to my terminal.
>
> — `spec.md §4, US-01, verbatim` · [Full text](../spec.md#4-user-stories)

> **As a** Player\
> **I want** a fresh attempt after a guard catches me or I fall from a platform edge\
> **So that** I can try the same level again from its starting arrangement.
>
> — `spec.md §4, US-05, verbatim` · [Full text](../spec.md#4-user-stories)

> **As a** Player\
> **I want** to advance through the three original levels and see a completion message\
> **So that** I know when I have finished the game.
>
> — `spec.md §4, US-06, verbatim` · [Full text](../spec.md#4-user-stories)

The full playthrough demonstrates that the Player can launch, recover from a later-level setback, finish, and quit on each supported platform.

## Inlined context

> Terminal fit — Every bundled level is playable at 80 columns by 24 rows, with the map, status, and controls visible — Complete the sequence at that terminal size on both target platforms.
> Compatibility — One documented launch command works on macOS and Linux with Python 3.11, the minimum supported version — Play the full sequence from the README on macOS and Linux using Python 3.11.
>
> — `spec.md §6, Terminal fit, Compatibility, abridged` · [Full text](../spec.md#6-non-functional-requirements)

> Record a full playthrough on each platform, including a restart on a later level. Time the first three successful full playthroughs, with at least one on each platform. Measure from launch to completion, including restarts. The target median is 10 minutes or less. Record incomplete runs and restart counts separately.
>
> — `spec.md §7, Release metrics, abridged` · [Full text](../spec.md#7-metrics--kpis)

> A restart restores the current level, a safe exit advances until the third level is complete, and completion remains visible until q.
>
> — `sad.md §6, Resolve the current attempt and advance the sequence, abridged` · [Full text](../sad.md#resolve-the-current-attempt-and-advance-the-sequence)

> Play each bundled map on both target platforms and verify completion routes, including a route without burning a hole.
>
> — `sad.md §11, Map reachability, abridged` · [Full text](../sad.md#11-risks-and-technical-debt)

If a slice is insufficient or conflicts with the code, open its linked source and follow the full text.

## Data delta

No DB changes.

## API contract

> Run the documented command at the minimum size and confirm that map, status, and controls stay visible. Verify resize pause and resume, later-level retry, and completion with q.
>
> — `contracts/cli.md §Interactive input and output, CLI behavior, abridged` · [Full text](../contracts/cli.md#interactive-input-and-output)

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

### AC-09 (US-05) — cross-context

> **Given** the Player has collected a chest or opened a floor hole during the current attempt\
> **When** a guard catches the Player or the Player falls from a platform edge\
> **Then** the current level restarts with the Player, guards, chests, floor, and chest count restored to their starting arrangement. Earlier completed levels stay complete in the session.
>
> — `spec.md §5, AC-09, verbatim` · [Full text](../spec.md#5-acceptance-criteria)

### AC-11 (US-06) — cross-context

> **Given** the Player has collected every chest in a level other than the third\
> **When** the Player reaches its exit\
> **Then** completion immediately advances the session to the next bundled level in order with that level's own starting arrangement.
>
> — `spec.md §5, AC-11, verbatim` · [Full text](../spec.md#5-acceptance-criteria)

### AC-12 (US-06) — happy path

> **Given** the Player has collected every chest in the third level\
> **When** the Player reaches its exit\
> **Then** the terminal shows that the sequence is complete, and the message stays visible until the Player presses `q` to return to a usable terminal.
>
> — `spec.md §5, AC-12, verbatim` · [Full text](../spec.md#5-acceptance-criteria)

## Checklist

- [ ] Record OS and Python version, terminal size, compile and unit results, launch and quit, later-level retry, and no-burn routes. Complete all three maps on macOS and Linux with Python 3.11. `docs/features/lode-runner/playtest-results.md`
- [ ] Record the first three successful timed runs, including at least one per platform. Compute the median and record incomplete runs and restart counts. `docs/features/lode-runner/playtest-results.md`

## Edge cases

| Case | Behaviour |
|---|---|
| A map cannot be finished without a burn | Record the route blocker against the affected map before release. |
| A platform is unavailable or a release target is missed | Record the blocker or reproduction and leave the relevant release check open. |

## Definition of Done

- [ ] The macOS and Linux full-sequence playtests record Python 3.11 results at 80 by 24, no-burn routes, later-level retries, and a median of at most 10 minutes across the first three complete runs.
- [ ] The inlined constraints hold.
- [ ] `python3 -m compileall -q terminal_runner tests` and `python3 -m unittest discover -s tests` pass for the applicable checkout.

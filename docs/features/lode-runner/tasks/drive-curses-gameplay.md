---
id: "T7"
title: "Render and drive gameplay through curses"
layer: "ports"
deps: ["T6"]
acs: ["AC-01", "AC-01a", "AC-03", "AC-03b", "AC-04", "AC-05", "AC-12"]
files_hint: ["terminal_runner/terminal.py", "tests/test_terminal.py"]
file: "docs/features/lode-runner/tasks/drive-curses-gameplay.md"
blocks: ["T8"]
owner: "Implementation lead"
estimate: "7h"
context_budget: "M"
status: "done"
step: "COMMIT"
---

# T7 — Render and drive gameplay through curses

## Place in the sequence

- **Blocked by** [T6 — Burn floor holes and resolve guard traps](./resolve-floor-hole-traps.md).
- **Blocks** [T8 — Wire startup preflight and the gameplay adapter](./wire-cli-startup.md).
- **Wave 6** Start after the listed prerequisites.
- **Lane** Shares `terminal_runner/terminal.py` with T8. The shared files serialize these tasks.

## Why (user story)

> **As a** Player\
> **I want** to launch from the README and quit using the displayed control\
> **So that** I can play when I have a few minutes and return to my terminal.
>
> — `spec.md §4, US-01, verbatim` · [Full text](../spec.md#4-user-stories)

> **As a** Player\
> **I want** to run across platforms, climb ladders, and see the objects on the map\
> **So that** I can choose and follow a route through the level.
>
> — `spec.md §4, US-02, verbatim` · [Full text](../spec.md#4-user-stories)

> **As a** Player\
> **I want** to collect chests and see when the exit is available\
> **So that** I can finish the level once I have collected them all.
>
> — `spec.md §4, US-03, verbatim` · [Full text](../spec.md#4-user-stories)

> **As a** Player\
> **I want** to advance through the three original levels and see a completion message\
> **So that** I know when I have finished the game.
>
> — `spec.md §4, US-06, verbatim` · [Full text](../spec.md#4-user-stories)

The terminal displays a playable attempt, translates each key to one command, and handles pause, resume, completion, and quit.

## Inlined context

> The Player crosses platforms, climbs ladders, collects chests, and burns temporary floor holes to delay guards until they climb out. The release targets interactive terminals on macOS and Linux.
>
> — `spec.md §1, Committed approach, abridged` · [Full text](../spec.md#1-context)

> Use `curses.wrapper`, map keystrokes to individual commands, measure elapsed active time, handle resize and quit, and render the game view.
>
> — `sad.md §5, terminal_runner/terminal.py, abridged` · [Full text](../sad.md#5-building-block-view)

> Terminal fit — Every bundled level is playable at 80 columns by 24 rows, with the map, status, and controls visible — Complete the sequence at that terminal size on both target platforms.
> Movement response — At least 95% of sampled valid movement keypresses are reflected on screen within 100 ms on each target platform — On each platform, time 40 discrete movement keypresses on a clear route, covering horizontal movement and climbing. Measure from keypress to the visible move.
>
> — `spec.md §6, Terminal fit, Movement response, abridged` · [Full text](../spec.md#6-non-functional-requirements)

> Wait without starting the first attempt while undersized. During an attempt, check dimensions before applying input or elapsed time, ignore gameplay input while paused, and use a fresh clock baseline on resume. Completion takes precedence over the size notice. Show completion as space permits and restore the full message after resizing. Quit via q from every state.
>
> — `sad.md §6, Start, play, and quit, abridged` · [Full text](../sad.md#start-play-and-quit)

> Pass at most one movement command per delivered keypress, including repeats. Redraw using the read-only game view and distinct terminal glyphs.
>
> — `sad.md §6, Move through a level, abridged` · [Full text](../sad.md#move-through-a-level)

> **Chosen** — elapsed active time. The adapter forwards individual commands when read and wakes often enough to update during idle play. The rules process deadlines in chronological order. At equal timestamps they resolve empty-hole closures, guard escapes, the Player command, and active guard movements in that order. A fall or catch interrupts that sequence, and successful exit completion is evaluated after it. The adapter suspends gameplay while the terminal is too small and uses a fresh clock baseline when resuming. Elapsed active time preserves independent guard and hole periods and avoids quantizing movement to a simulation step.
>
> — `adr/0001-advance-gameplay-by-elapsed-active-time.md §Decision outcome, ADR-0001, verbatim` · [Full text](../adr/0001-advance-gameplay-by-elapsed-active-time.md#decision-outcome)

> **Chosen** — read-only game view. The game resolves current level layers and status into one render input. The terminal owns glyph selection, clipping, controls, and layout. The game view exposes domain state without curses types.
>
> — `adr/0005-render-from-a-read-only-game-view.md §Decision outcome, ADR-0005, verbatim` · [Full text](../adr/0005-render-from-a-read-only-game-view.md#decision-outcome)

> Replace the blocking scaffold loop and verify idle advancement, undersize pause, resume, quit, and movement response on both target platforms.
>
> — `sad.md §11, Gameplay clock and resize pause, abridged` · [Full text](../sad.md#11-risks-and-technical-debt)

If a slice is insufficient or conflicts with the code, open its linked source and follow the full text.

## Data delta

No DB changes.

## API contract

> Show the map, controls, chest count, and exit availability at 80 columns by 24 rows. Display movement and burn bindings and q. Ignore unsupported keys. Keep the completion message visible, shortened as needed, until q. The exact movement and burn bindings are open.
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

### AC-03 (US-02) — happy path

> **Given** the Player is in an original level with connected platforms and a ladder\
> **When** the Player moves left or right on a platform or climbs up or down on the ladder\
> **Then** the Player moves in the requested direction along the available route and can distinguish platforms, ladders, chests, exits, guards, and open floor holes when present.
>
> — `spec.md §5, AC-03, verbatim` · [Full text](../spec.md#5-acceptance-criteria)

### AC-03b (US-02, US-04) — domain invariant

> **Given** the Player has a clear route\
> **When** the terminal delivers a movement keypress\
> **Then** the Player moves one cell per valid keypress, including repeats from a held key. Without another movement keypress, the Player stops moving and the guards continue to act.
>
> — `spec.md §5, AC-03b, verbatim` · [Full text](../spec.md#5-acceptance-criteria)

### AC-04 (US-03) — happy path

> **Given** a chest remains on the map\
> **When** the Player reaches its location\
> **Then** the chest disappears and the remaining chest count decreases once. A count of zero tells the Player that the exit is available.
>
> — `spec.md §5, AC-04, verbatim` · [Full text](../spec.md#5-acceptance-criteria)

### AC-05 (US-03) — domain invariant

> **Given** at least one chest remains in the current level\
> **When** the Player reaches the exit\
> **Then** the current level stays active and the display shows that chests remain.
>
> — `spec.md §5, AC-05, verbatim` · [Full text](../spec.md#5-acceptance-criteria)

### AC-12 (US-06) — happy path

> **Given** the Player has collected every chest in the third level\
> **When** the Player reaches its exit\
> **Then** the terminal shows that the sequence is complete, and the message stays visible until the Player presses `q` to return to a usable terminal.
>
> — `spec.md §5, AC-12, verbatim` · [Full text](../spec.md#5-acceptance-criteria)

## Checklist

- [ ] Add the gameplay adapter entry used by T8, receiving a way to start the prepared Session once the viewport fits. Keep the existing scaffold launch path usable until T8 switches callers. `terminal_runner/terminal.py`
- [ ] Use curses.wrapper and bounded input waits with a monotonic clock. Handle resize and quit before forwarding gameplay time or commands. Draw all required glyphs and status from the read-only view. `terminal_runner/terminal.py`
- [ ] Use a controlled screen and clock to assert rendering, one-command input, stalled timers during pause, and completion precedence. Exercise the new adapter entry directly. `tests/test_terminal.py`

## Edge cases

| Case | Behaviour |
|---|---|
| Too small at startup | Display the minimum size as space permits, accept q, and wait to create the first attempt. |
| Shrink during play and expand later | Discard paused time and gameplay input, then redraw the same attempt. |
| Shrink while complete | Keep shortened completion visible and restore the full message when space returns. |
| Unknown key or idle timeout | Advance active time without a movement command. |

## Definition of Done

- [ ] The test_renders_game_view, test_one_command_per_key, test_undersize_pauses_active_time, and test_completion_survives_resize_and_quits unittest cases pass.
- [ ] The inlined constraints hold.
- [ ] `python3 -m compileall -q terminal_runner tests` and `python3 -m unittest discover -s tests` pass for the applicable checkout.

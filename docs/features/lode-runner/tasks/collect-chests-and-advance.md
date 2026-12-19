---
id: "T4"
title: "Collect chests and advance the session"
layer: "app"
deps: ["T3"]
acs: ["AC-04", "AC-05", "AC-10", "AC-11", "AC-12"]
files_hint: ["terminal_runner/game.py", "tests/test_game.py"]
file: "docs/features/lode-runner/tasks/collect-chests-and-advance.md"
blocks: ["T5"]
owner: "Implementation lead"
estimate: "4h"
context_budget: "M"
status: "done"
step: "COMMIT"
---

# T4 — Collect chests and advance the session

## Place in the sequence

- **Blocked by** [T3 — Create attempts and resolve Player traversal](./create-attempts-and-traverse.md).
- **Blocks** [T5 — Advance active time and pursue the Player with guards](./schedule-guard-pursuit.md).
- **Wave 3** Start after the listed prerequisites.
- **Lane** Shares `terminal_runner/game.py` with T3, T5, T6 and `tests/test_game.py` with T3, T5, T6. The shared files serialize these tasks.

## Why (user story)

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

This task ties the current attempt's chests to exit availability and makes the safe exit advance or finish the session.

## Inlined context

> A guard catch or a fall from a platform edge restarts the current level. Progress stays in the current session.
>
> — `spec.md §1, Committed approach, abridged` · [Full text](../spec.md#1-context)

> Own Session progression and the current attempt. Apply movement, support, catch, chest, exit, guard pursuit, and floor-hole rules. Produce a read-only game view.
>
> — `sad.md §5, terminal_runner/game.py, abridged` · [Full text](../sad.md#5-building-block-view)

> Remove a reached chest and decrement the count once. A positive count keeps the exit unavailable. At zero, the exit becomes available. Reaching it can complete the level only after catch resolution at that timestamp.
>
> — `sad.md §6, Collect chests and unlock the exit, abridged` · [Full text](../sad.md#collect-chests-and-unlock-the-exit)

> A safe unlocked exit advances to the next retained definition and initializes its attempt. The third exit sets sequence completion. A fresh process begins at the first level.
>
> — `sad.md §6, Resolve the current attempt and advance the sequence, abridged` · [Full text](../sad.md#resolve-the-current-attempt-and-advance-the-sequence)

> **Chosen** — elapsed active time. The adapter forwards individual commands when read and wakes often enough to update during idle play. The rules process deadlines in chronological order. At equal timestamps they resolve empty-hole closures, guard escapes, the Player command, and active guard movements in that order. A fall or catch interrupts that sequence, and successful exit completion is evaluated after it. The adapter suspends gameplay while the terminal is too small and uses a fresh clock baseline when resuming. Elapsed active time preserves independent guard and hole periods and avoids quantizing movement to a simulation step.
>
> — `adr/0001-advance-gameplay-by-elapsed-active-time.md §Decision outcome, ADR-0001, verbatim` · [Full text](../adr/0001-advance-gameplay-by-elapsed-active-time.md#decision-outcome)

> **Chosen** — immutable definitions and separate attempt state. The loader owns the starting representation and the game owns the changing entities and overlays. Replacing the attempt recreates actor state, chests, holes, and deadlines together. The current level index stays in the Session.
>
> — `adr/0003-keep-level-definitions-immutable.md §Decision outcome, ADR-0003, verbatim` · [Full text](../adr/0003-keep-level-definitions-immutable.md#decision-outcome)

> **Chosen** — retain parsed definitions from preflight. The entry point passes the loader's complete validated result into the Session before entering curses. Advancing and retrying require no later filesystem reads or parsing.
>
> — `adr/0004-retain-preflighted-level-definitions.md §Decision outcome, ADR-0004, verbatim` · [Full text](../adr/0004-retain-preflighted-level-definitions.md#decision-outcome)

> **Chosen** — read-only game view. The game resolves current level layers and status into one render input. The terminal owns glyph selection, clipping, controls, and layout. The game view exposes domain state without curses types.
>
> — `adr/0005-render-from-a-read-only-game-view.md §Decision outcome, ADR-0005, verbatim` · [Full text](../adr/0005-render-from-a-read-only-game-view.md#decision-outcome)

If a slice is insufficient or conflicts with the code, open its linked source and follow the full text.

## Data delta

No DB changes.

## API contract

Internal — no API surface.

## Acceptance criteria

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

### AC-10 (US-06) — authorization

> **Given** the Player previously reached a later level and quit that session\
> **When** the Player starts a new session\
> **Then** only the first level is available to play, and access to later levels requires completing the earlier levels in the new session.
>
> — `spec.md §5, AC-10, verbatim` · [Full text](../spec.md#5-acceptance-criteria)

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

- [ ] Track remaining chest positions in the attempt and expose the count and exit availability in the read-only view. `terminal_runner/game.py`
- [ ] Evaluate safe exit completion at the end of the update, initialize the next attempt, and preserve the completed state until quit. Keep the exit decision at the point where T5 can resolve catches first. `terminal_runner/game.py`
- [ ] Cover repeated chest visits, the locked exit, two immediate advances, final completion, and a fresh session after a completed one. `tests/test_game.py`

## Edge cases

| Case | Behaviour |
|---|---|
| The same chest cell is visited again | The count changes only on the first visit. |
| The Player reaches an exit while chests remain | The level stays active with a positive count. |
| Commands arrive after final completion | The completion state remains unchanged. |

## Definition of Done

- [ ] The test_chest_collection_and_locked_exit and test_session_advances_through_final_exit unittest cases pass for exit availability, ordered advancement, and stable completion.
- [ ] The inlined constraints hold.
- [ ] `python3 -m compileall -q terminal_runner tests` and `python3 -m unittest discover -s tests` pass for the applicable checkout.

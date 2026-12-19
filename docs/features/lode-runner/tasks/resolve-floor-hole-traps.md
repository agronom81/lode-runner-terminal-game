---
id: "T6"
title: "Burn floor holes and resolve guard traps"
layer: "app"
deps: ["T5"]
acs: ["AC-07", "AC-07a", "AC-07b", "AC-08", "AC-09", "AC-09b"]
files_hint: ["terminal_runner/game.py", "tests/test_game.py"]
file: "docs/features/lode-runner/tasks/resolve-floor-hole-traps.md"
blocks: ["T7"]
owner: "Implementation lead"
estimate: "7h"
context_budget: "M"
status: "done"
step: "COMMIT"
---

# T6 — Burn floor holes and resolve guard traps

## Place in the sequence

- **Blocked by** [T5 — Advance active time and pursue the Player with guards](./schedule-guard-pursuit.md).
- **Blocks** [T7 — Render and drive gameplay through curses](./drive-curses-gameplay.md).
- **Wave 5** Start after the listed prerequisites.
- **Lane** Shares `terminal_runner/game.py` with T3, T4, T5 and `tests/test_game.py` with T3, T4, T5. The shared files serialize these tasks.

## Why (user story)

> **As a** Player\
> **I want** to outrun guards and burn a floor hole to either side\
> **So that** I can delay a pursuing guard and reach a safe position.
>
> — `spec.md §4, US-04, verbatim` · [Full text](../spec.md#4-user-stories)

> **As a** Player\
> **I want** a fresh attempt after a guard catches me or I fall from a platform edge\
> **So that** I can try the same level again from its starting arrangement.
>
> — `spec.md §4, US-05, verbatim` · [Full text](../spec.md#4-user-stories)

The Player can burn either side, cross the opening safely, and delay a guard until it climbs out.

## Inlined context

> The Player crosses platforms, climbs ladders, collects chests, and burns temporary floor holes to delay guards until they climb out. The third offers both traversal and floor-hole tactics.
>
> — `spec.md §1, Committed approach, abridged` · [Full text](../spec.md#1-context)

> Own Session progression and the current attempt. Apply movement, support, catch, chest, exit, guard pursuit, and floor-hole rules. Produce a read-only game view.
>
> — `sad.md §5, terminal_runner/game.py, abridged` · [Full text](../sad.md#5-building-block-view)

> Burn only intact diagonal floor with an empty cell above it. A guard prefers a route avoiding holes, then tries eligible unoccupied holes and becomes trapped upon entry. An empty hole closes by its deadline. On escape, another guard above delays the climb by one guard movement interval. The Player above is caught. A clear climb uses the guard's move and schedules closure.
>
> — `sad.md §6, Pursue the Player and resolve floor holes, abridged` · [Full text](../sad.md#pursue-the-player-and-resolve-floor-holes)

> At the same timestamp process empty-hole closures, guard escapes, the Player command, and active guard moves in that order. Check catches after actor moves and discard old deadlines on restart. Walking above an open hole is supported.
>
> — `sad.md §6, Resolve the current attempt and advance the sequence, abridged` · [Full text](../sad.md#resolve-the-current-attempt-and-advance-the-sequence)

> **Chosen** — elapsed active time. The adapter forwards individual commands when read and wakes often enough to update during idle play. The rules process deadlines in chronological order. At equal timestamps they resolve empty-hole closures, guard escapes, the Player command, and active guard movements in that order. A fall or catch interrupts that sequence, and successful exit completion is evaluated after it. The adapter suspends gameplay while the terminal is too small and uses a fresh clock baseline when resuming. Elapsed active time preserves independent guard and hole periods and avoids quantizing movement to a simulation step.
>
> — `adr/0001-advance-gameplay-by-elapsed-active-time.md §Decision outcome, ADR-0001, verbatim` · [Full text](../adr/0001-advance-gameplay-by-elapsed-active-time.md#decision-outcome)

> **Chosen** — search the board at each guard move. Reuse platform and ladder geometry checks and block cells occupied by another guard. Consider neighboring cells in fixed left, right, up, down order. First search for a route without entering an open hole. If that search fails, search again with eligible unoccupied holes treated as supported crossings for planning only. Follow that route as far as its first hole, which traps the guard when entered. Move one cell per due guard action and recompute from the current board for each action. If neither search finds a route, wait for the next guard action.
>
> — `adr/0002-search-current-traversal-for-guards.md §Decision outcome, ADR-0002, verbatim` · [Full text](../adr/0002-search-current-traversal-for-guards.md#decision-outcome)

> **Chosen** — immutable definitions and separate attempt state. The loader owns the starting representation and the game owns the changing entities and overlays. Replacing the attempt recreates actor state, chests, holes, and deadlines together. The current level index stays in the Session.
>
> — `adr/0003-keep-level-definitions-immutable.md §Decision outcome, ADR-0003, verbatim` · [Full text](../adr/0003-keep-level-definitions-immutable.md#decision-outcome)

> **Chosen** — read-only game view. The game resolves current level layers and status into one render input. The terminal owns glyph selection, clipping, controls, and layout. The game view exposes domain state without curses types.
>
> — `adr/0005-render-from-a-read-only-game-view.md §Decision outcome, ADR-0005, verbatim` · [Full text](../adr/0005-render-from-a-read-only-game-view.md#decision-outcome)

> Compare the same pursuit with a hole and without one, on both sides of the Player, before finalizing the empty-hole lifetime, guard trap duration, and closure after escape.
>
> — `sad.md §11, Hole timing, abridged` · [Full text](../sad.md#11-risks-and-technical-debt)

If a slice is insufficient or conflicts with the code, open its linked source and follow the full text.

## Data delta

No DB changes.

## API contract

Internal — no API surface.

## Acceptance criteria

### AC-07 (US-04) — happy path

> **Given** the cell one row below and one column to the chosen side of the Player is intact floor, and the cell directly above the target is empty\
> **When** the Player burns it on the left or right\
> **Then** a floor hole opens on that side, a guard that reaches the hole is held until it climbs out and can resume pursuit, and the floor then returns to its prior state. The Player can cross the open hole without falling into it.
>
> — `spec.md §5, AC-07, verbatim` · [Full text](../spec.md#5-acceptance-criteria)

### AC-07a (US-04) — edge case

> **Given** an open floor hole has held no guard\
> **When** the empty hole reaches its closing time\
> **Then** the floor returns to its prior state automatically.
>
> — `spec.md §5, AC-07a, verbatim` · [Full text](../spec.md#5-acceptance-criteria)

### AC-07b (US-04, US-05) — edge case

> **Given** a guard is trapped in an open floor hole\
> **When** the Player crosses the hole while the guard remains trapped\
> **Then** the Player crosses without being caught by that guard. The guard can catch the Player again once it climbs out.
>
> — `spec.md §5, AC-07b, verbatim` · [Full text](../spec.md#5-acceptance-criteria)

### AC-08 (US-04) — error

> **Given** the target lies outside the map, the target is missing intact floor, or the cell above it is occupied by a ladder, a guard, or any other map feature\
> **When** the Player attempts to burn a hole there\
> **Then** the map remains unchanged and the Player can continue playing.
>
> — `spec.md §5, AC-08, verbatim` · [Full text](../spec.md#5-acceptance-criteria)

### AC-09 (US-05) — cross-context

> **Given** the Player has collected a chest or opened a floor hole during the current attempt\
> **When** a guard catches the Player or the Player falls from a platform edge\
> **Then** the current level restarts with the Player, guards, chests, floor, and chest count restored to their starting arrangement. Earlier completed levels stay complete in the session.
>
> — `spec.md §5, AC-09, verbatim` · [Full text](../spec.md#5-acceptance-criteria)

### AC-09b (US-02, US-05) — edge case

> **Given** the Player is at a platform edge\
> **When** the Player steps off the edge into unsupported space\
> **Then** the current level restarts immediately, even if a lower platform lies beneath the Player. Entering a reachable ladder and crossing an open floor hole are supported moves that do not trigger a fall.
>
> — `spec.md §5, AC-09b, verbatim` · [Full text](../spec.md#5-acceptance-criteria)

## Checklist

- [ ] Add left and right burn commands, attempt-owned hole deadlines, and safe Player traversal above an open hole. Expose holes and trap state through the view. `terminal_runner/game.py`
- [ ] Implement hole-aware pursuit and escape with the required ordering. Restore floor on closure and discard holes, traps, and deadlines on restart. `terminal_runner/game.py`
- [ ] Test both burn sides, invalid targets, route preference and fallback, empty closure, blocked escape, escape catches, and full restoration on retry. `tests/test_game.py`

## Edge cases

| Case | Behaviour |
|---|---|
| Outside the map, no intact floor, or upper cell occupied by terrain or an actor | Ignore the command and leave the map unchanged. |
| A guard is trapped while the Player crosses | The Player crosses safely until the guard escapes. |
| Another guard blocks the escape cell | Keep the hole open and retry at the next guard interval. |
| The Player occupies the escape cell | The escape causes a catch and restart. |
| A guard escapes into clear space | It uses its movement for that timestamp and starts the closure timer. |

## Definition of Done

- [ ] The test_burn_targets, test_hole_route_preference_and_trap, test_empty_hole_closes, test_guard_escape, and test_retry_discards_traps_and_timers unittest cases pass.
- [ ] The inlined constraints hold.
- [ ] `python3 -m compileall -q terminal_runner tests` and `python3 -m unittest discover -s tests` pass for the applicable checkout.

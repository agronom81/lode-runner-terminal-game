---
id: "T5"
title: "Advance active time and pursue the Player with guards"
layer: "app"
deps: ["T4"]
acs: ["AC-03b", "AC-06", "AC-06a", "AC-09", "AC-09a"]
files_hint: ["terminal_runner/game.py", "tests/test_game.py"]
file: "docs/features/lode-runner/tasks/schedule-guard-pursuit.md"
blocks: ["T6"]
owner: "Implementation lead"
estimate: "7h"
context_budget: "M"
status: "done"
step: "COMMIT"
---

# T5 — Advance active time and pursue the Player with guards

## Place in the sequence

- **Blocked by** [T4 — Collect chests and advance the session](./collect-chests-and-advance.md).
- **Blocks** [T6 — Burn floor holes and resolve guard traps](./resolve-floor-hole-traps.md).
- **Wave 4** Start after the listed prerequisites.
- **Lane** Shares `terminal_runner/game.py` with T3, T4, T6 and `tests/test_game.py` with T3, T4, T6. The shared files serialize these tasks.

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

> **As a** Player\
> **I want** to advance through the three original levels and see a completion message\
> **So that** I know when I have finished the game.
>
> — `spec.md §4, US-06, verbatim` · [Full text](../spec.md#4-user-stories)

Guards pursue across connected platforms during idle time, and a catch resets the attempt before an exit can count.

## Inlined context

> The Player crosses platforms, climbs ladders, collects chests, and burns temporary floor holes to delay guards until they climb out. A guard catch or a fall from a platform edge restarts the current level.
>
> — `spec.md §1, Committed approach, abridged` · [Full text](../spec.md#1-context)

> Own Session progression and the current attempt. Apply movement, support, catch, chest, exit, guard pursuit, and floor-hole rules. Produce a read-only game view.
>
> — `sad.md §5, terminal_runner/game.py, abridged` · [Full text](../sad.md#5-building-block-view)

> Process due actions on idle updates. One guard move follows the current traversable route or waits when none exists. Repeated valid Player moves can widen the gap on a clear platform.
>
> — `sad.md §6, Pursue the Player and resolve floor holes, abridged` · [Full text](../sad.md#pursue-the-player-and-resolve-floor-holes)

> Process the oldest timestamp first. At the same timestamp apply the Player command before due active guard moves and use starting-map row order, left to right, for guard ties. Check catches after each actor move, then confirm a safe exit only after all events at that timestamp. Cancel old work on restart.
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

> Compare the same escape route on both platforms, including a turn and a ladder, before finalizing the guard movement rate.
>
> — `sad.md §11, Guard pacing, abridged` · [Full text](../sad.md#11-risks-and-technical-debt)

If a slice is insufficient or conflicts with the code, open its linked source and follow the full text.

## Data delta

No DB changes.

## API contract

Internal — no API surface.

## Acceptance criteria

### AC-03b (US-02, US-04) — domain invariant

> **Given** the Player has a clear route\
> **When** the terminal delivers a movement keypress\
> **Then** the Player moves one cell per valid keypress, including repeats from a held key. Without another movement keypress, the Player stops moving and the guards continue to act.
>
> — `spec.md §5, AC-03b, verbatim` · [Full text](../spec.md#5-acceptance-criteria)

### AC-06 (US-04) — happy path

> **Given** a guard is pursuing the Player across a clear platform\
> **When** the Player runs away while the guard follows\
> **Then** the Player can widen the gap on that stretch, and the guard keeps moving while the Player waits without pressing a key.
>
> — `spec.md §5, AC-06, verbatim` · [Full text](../spec.md#5-acceptance-criteria)

### AC-06a (US-04) — cross-context

> **Given** a guard and the Player are on different platform heights connected by a traversable route\
> **When** the Player waits on the other height\
> **Then** the guard pursues the Player along the connected route, using ladders and moving across intermediate platforms as needed.
>
> — `spec.md §5, AC-06a, verbatim` · [Full text](../spec.md#5-acceptance-criteria)

### AC-09 (US-05) — cross-context

> **Given** the Player has collected a chest or opened a floor hole during the current attempt\
> **When** a guard catches the Player or the Player falls from a platform edge\
> **Then** the current level restarts with the Player, guards, chests, floor, and chest count restored to their starting arrangement. Earlier completed levels stay complete in the session.
>
> — `spec.md §5, AC-09, verbatim` · [Full text](../spec.md#5-acceptance-criteria)

### AC-09a (US-05, US-06) — cross-context

> **Given** the Player has collected every chest in the current level\
> **When** a guard catches the Player at the same instant the Player reaches the exit\
> **Then** the current level restarts. Level completion requires reaching the exit without being caught.
>
> — `spec.md §5, AC-09a, verbatim` · [Full text](../spec.md#5-acceptance-criteria)

## Checklist

- [ ] Accept elapsed active time with at most one command. Process due guard actions in chronological order with a single update order that T6 can extend. `terminal_runner/game.py`
- [ ] Search the live board for a legal shortest route, use the accepted neighbor order, and expose guard positions. Implement contact and attempt replacement before exit confirmation. `terminal_runner/game.py`
- [ ] Use deterministic elapsed time to verify idle pursuit, cross-height routing, no-route waits, stable ties, and catch precedence. Leave tuning evidence to T10. `tests/test_game.py`

## Edge cases

| Case | Behaviour |
|---|---|
| A guard has no legal route | It waits until its next due action. |
| The Player reaches an unlocked exit at the time of a catch | Restart this level and retain earlier completions. |
| Several deadlines are due when a catch occurs | Discard remaining work for that replaced attempt. |

## Definition of Done

- [ ] The test_idle_guard_pursuit_across_heights, test_player_can_widen_gap, test_guard_deadlines_in_order, and test_catch_at_exit_restarts_current_level unittest cases pass.
- [ ] The inlined constraints hold.
- [ ] `python3 -m compileall -q terminal_runner tests` and `python3 -m unittest discover -s tests` pass for the applicable checkout.

---
id: "T3"
title: "Create attempts and resolve Player traversal"
layer: "app"
deps: ["T1"]
acs: ["AC-03", "AC-03a", "AC-03b", "AC-09b", "AC-10"]
files_hint: ["terminal_runner/game.py", "tests/test_game.py"]
file: "docs/features/lode-runner/tasks/create-attempts-and-traverse.md"
blocks: ["T4"]
owner: "Implementation lead"
estimate: "5h"
context_budget: "M"
status: "done"
step: "COMMIT"
---

# T3 — Create attempts and resolve Player traversal

## Place in the sequence

- **Blocked by** [T1 — Parse and preflight the ordered level bundle](./preflight-level-bundle.md).
- **Blocks** [T4 — Collect chests and advance the session](./collect-chests-and-advance.md).
- **Wave 2** Start after the listed prerequisites.
- **Lane** Shares `terminal_runner/game.py` with T4, T5, T6 and `tests/test_game.py` with T4, T5, T6. The shared files serialize these tasks.

## Why (user story)

> **As a** Player\
> **I want** to run across platforms, climb ladders, and see the objects on the map\
> **So that** I can choose and follow a route through the level.
>
> — `spec.md §4, US-02, verbatim` · [Full text](../spec.md#4-user-stories)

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

The Player starts on the first map, moves one cell per valid command, and immediately retries that map after an unsupported horizontal step.

## Inlined context

> The Player crosses platforms, climbs ladders, collects chests, and burns temporary floor holes to delay guards until they climb out. A guard catch or a fall from a platform edge restarts the current level. Progress stays in the current session.
>
> — `spec.md §1, Committed approach, abridged` · [Full text](../spec.md#1-context)

> Own Session progression and the current attempt. Apply movement, support, catch, chest, exit, guard pursuit, and floor-hole rules. Produce a read-only game view.
>
> — `sad.md §5, terminal_runner/game.py, abridged` · [Full text](../sad.md#5-building-block-view)

> Move one cell on a supported route, including onto a reachable ladder or across an open hole. A vertical move needs a ladder at either endpoint and a traversable, supported destination. Restart on a horizontal step into unsupported space. A blocked move or absent movement command leaves the Player in place.
>
> — `sad.md §6, Move through a level, abridged` · [Full text](../sad.md#move-through-a-level)

> Build the fresh attempt from its starting arrangement. Cancel pending work for a replaced attempt. A fresh process starts with the first level.
>
> — `sad.md §6, Resolve the current attempt and advance the sequence, abridged` · [Full text](../sad.md#resolve-the-current-attempt-and-advance-the-sequence)

> **Chosen** — immutable definitions and separate attempt state. The loader owns the starting representation and the game owns the changing entities and overlays. Replacing the attempt recreates actor state, chests, holes, and deadlines together. The current level index stays in the Session.
>
> — `adr/0003-keep-level-definitions-immutable.md §Decision outcome, ADR-0003, verbatim` · [Full text](../adr/0003-keep-level-definitions-immutable.md#decision-outcome)

> **Chosen** — read-only game view. The game resolves current level layers and status into one render input. The terminal owns glyph selection, clipping, controls, and layout. The game view exposes domain state without curses types.
>
> — `adr/0005-render-from-a-read-only-game-view.md §Decision outcome, ADR-0005, verbatim` · [Full text](../adr/0005-render-from-a-read-only-game-view.md#decision-outcome)

If a slice is insufficient or conflicts with the code, open its linked source and follow the full text.

## Data delta

No DB changes.

## API contract

Internal — no API surface.

## Acceptance criteria

### AC-03 (US-02) — happy path

> **Given** the Player is in an original level with connected platforms and a ladder\
> **When** the Player moves left or right on a platform or climbs up or down on the ladder\
> **Then** the Player moves in the requested direction along the available route and can distinguish platforms, ladders, chests, exits, guards, and open floor holes when present.
>
> — `spec.md §5, AC-03, verbatim` · [Full text](../spec.md#5-acceptance-criteria)

### AC-03a (US-02) — edge case

> **Given** the Player is on or immediately above or below a ladder\
> **When** the Player attempts to move vertically by one cell in the same column\
> **Then** the move succeeds if either cell is a ladder and the destination is traversable and supported. This permits the Player to enter from a supported cell adjoining the ladder vertically and to leave onto a supported cell at either end.
>
> — `spec.md §5, AC-03a, verbatim` · [Full text](../spec.md#5-acceptance-criteria)

### AC-03b (US-02, US-04) — domain invariant

> **Given** the Player has a clear route\
> **When** the terminal delivers a movement keypress\
> **Then** the Player moves one cell per valid keypress, including repeats from a held key. Without another movement keypress, the Player stops moving and the guards continue to act.
>
> — `spec.md §5, AC-03b, verbatim` · [Full text](../spec.md#5-acceptance-criteria)

### AC-09b (US-02, US-05) — edge case

> **Given** the Player is at a platform edge\
> **When** the Player steps off the edge into unsupported space\
> **Then** the current level restarts immediately, even if a lower platform lies beneath the Player. Entering a reachable ladder and crossing an open floor hole are supported moves that do not trigger a fall.
>
> — `spec.md §5, AC-09b, verbatim` · [Full text](../spec.md#5-acceptance-criteria)

### AC-10 (US-06) — authorization

> **Given** the Player previously reached a later level and quit that session\
> **When** the Player starts a new session\
> **Then** only the first level is available to play, and access to later levels requires completing the earlier levels in the new session.
>
> — `spec.md §5, AC-10, verbatim` · [Full text](../spec.md#5-acceptance-criteria)

## Checklist

- [ ] Create a Session over the ordered definitions and initialize its first attempt. Keep the attempt replacement path reusable for later catches. `terminal_runner/game.py`
- [ ] Implement traversal and the minimal read-only game view needed to observe position and resets. Model support so T6 can extend it for open holes. `terminal_runner/game.py`
- [ ] Exercise first-level initialization, horizontal movement, ladder endpoints, blocked inputs, and an unsupported step over a lower platform. `tests/test_game.py`

## Edge cases

| Case | Behaviour |
|---|---|
| Wall or out-of-bounds move | The Player stays on the current cell. |
| Vertical move has no ladder endpoint, or its destination lacks support | The Player stays on the current cell. |
| Unsupported step with a lower platform beneath | Restart immediately at the current level's Player start. |

## Definition of Done

- [ ] The test_player_traversal, test_unsupported_step_restarts_attempt, and test_fresh_session_starts_on_first_level unittest cases pass with terminal-free fixtures.
- [ ] The inlined constraints hold.
- [ ] `python3 -m compileall -q terminal_runner tests` and `python3 -m unittest discover -s tests` pass for the applicable checkout.

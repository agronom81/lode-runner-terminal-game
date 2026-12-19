---
id: "T2"
title: "Author three original level maps"
layer: "app"
deps: ["T1"]
acs: ["AC-02a", "AC-03", "AC-07", "AC-11"]
files_hint: ["terminal_runner/assets/levels/", "tests/test_bundled_levels.py"]
file: "docs/features/lode-runner/tasks/author-original-levels.md"
blocks: ["T8"]
owner: "Implementation lead"
estimate: "5h"
context_budget: "M"
status: "done"
step: "COMMIT"
---

# T2 — Author three original level maps

## Place in the sequence

- **Blocked by** [T1 — Parse and preflight the ordered level bundle](./preflight-level-bundle.md).
- **Blocks** [T8 — Wire startup preflight and the gameplay adapter](./wire-cli-startup.md).
- **Wave 2** Start after the listed prerequisites.
- **Lane** Independent file set.

## Why (user story)

> **As a** Player\
> **I want** to run across platforms, climb ladders, and see the objects on the map\
> **So that** I can choose and follow a route through the level.
>
> — `spec.md §4, US-02, verbatim` · [Full text](../spec.md#4-user-stories)

> **As a** Player\
> **I want** to outrun guards and burn a floor hole to either side\
> **So that** I can delay a pursuing guard and reach a safe position.
>
> — `spec.md §4, US-04, verbatim` · [Full text](../spec.md#4-user-stories)

> **As a** Player\
> **I want** to advance through the three original levels and see a completion message\
> **So that** I know when I have finished the game.
>
> — `spec.md §4, US-06, verbatim` · [Full text](../spec.md#4-user-stories)

The bundled maps give the Player a traversal lesson, a chase with a floor-hole option, and a final level combining both.

## Inlined context

> It adds an ordered sequence of three original levels. The first introduces traversal, the second introduces floor-hole tactics, and the third combines them. The third offers both traversal and floor-hole tactics.
>
> — `spec.md §1, Committed approach, abridged` · [Full text](../spec.md#1-context)

> Bundle the three original maps as read-only UTF-8 text.
>
> — `sad.md §5, terminal_runner/assets/levels/, abridged` · [Full text](../sad.md#5-building-block-view)

> Terminal fit — Every bundled level is playable at 80 columns by 24 rows, with the map, status, and controls visible — Complete the sequence at that terminal size on both target platforms.
>
> — `spec.md §6, Terminal fit, abridged` · [Full text](../spec.md#6-non-functional-requirements)

> The bundled maps are read at startup. Preflight validates their syntax and required symbols. Map reachability is verified through pre-release playtesting.
>
> — `sad.md §6, Start, play, and quit, abridged` · [Full text](../sad.md#start-play-and-quit)

> **Chosen** — retain parsed definitions from preflight. The entry point passes the loader's complete validated result into the Session before entering curses. Advancing and retrying require no later filesystem reads or parsing.
>
> — `adr/0004-retain-preflighted-level-definitions.md §Decision outcome, ADR-0004, verbatim` · [Full text](../adr/0004-retain-preflighted-level-definitions.md#decision-outcome)

> Play each bundled map on both target platforms and verify completion routes, including a route without burning a hole.
>
> — `sad.md §11, Map reachability, abridged` · [Full text](../sad.md#11-risks-and-technical-debt)

If a slice is insufficient or conflicts with the code, open its linked source and follow the full text.

## Data delta

No DB changes.

## API contract

Internal — no API surface.

## Acceptance criteria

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

### AC-03 (US-02) — happy path

> **Given** the Player is in an original level with connected platforms and a ladder\
> **When** the Player moves left or right on a platform or climbs up or down on the ladder\
> **Then** the Player moves in the requested direction along the available route and can distinguish platforms, ladders, chests, exits, guards, and open floor holes when present.
>
> — `spec.md §5, AC-03, verbatim` · [Full text](../spec.md#5-acceptance-criteria)

### AC-07 (US-04) — happy path

> **Given** the cell one row below and one column to the chosen side of the Player is intact floor, and the cell directly above the target is empty\
> **When** the Player burns it on the left or right\
> **Then** a floor hole opens on that side, a guard that reaches the hole is held until it climbs out and can resume pursuit, and the floor then returns to its prior state. The Player can cross the open hole without falling into it.
>
> — `spec.md §5, AC-07, verbatim` · [Full text](../spec.md#5-acceptance-criteria)

### AC-11 (US-06) — cross-context

> **Given** the Player has collected every chest in a level other than the third\
> **When** the Player reaches its exit\
> **Then** completion immediately advances the session to the next bundled level in order with that level's own starting arrangement.
>
> — `spec.md §5, AC-11, verbatim` · [Full text](../spec.md#5-acceptance-criteria)

## Checklist

- [ ] Create three original UTF-8 grids using the filenames and order declared in T1. Leave space within 80 by 24 for status and controls. `terminal_runner/assets/levels/`
- [ ] Trace a plausible no-burn route through all chests to each exit and allow usable burn targets in the chase layouts. Full playability is checked in T10. `terminal_runner/assets/levels/`
- [ ] Load the real bundle and assert three distinct definitions in the loader's order. `tests/test_bundled_levels.py`

## Edge cases

| Case | Behaviour |
|---|---|
| Grid would leave no room for status or controls | Trim the layout so the full view fits at 80 by 24. |
| A chase makes burning mandatory | Adjust the layout so the Player has a route to finish without burning. |

## Definition of Done

- [ ] The test_bundled_levels_preflight_in_order unittest case passes for three original maps with layouts sized for the minimum viewport.
- [ ] The inlined constraints hold.
- [ ] `python3 -m compileall -q terminal_runner tests` and `python3 -m unittest discover -s tests` pass for the applicable checkout.

---
id: "T11"
title: "Measure input response and compare chase timing"
layer: "tests"
deps: ["T9"]
acs: ["AC-03b", "AC-06", "AC-06a", "AC-07", "AC-07a", "AC-07b"]
files_hint: ["docs/features/lode-runner/gameplay-timing-results.md"]
file: "docs/features/lode-runner/tasks/verify-gameplay-timing.md"
blocks: []
owner: "Implementation lead"
estimate: "4h"
context_budget: "M"
status: "done"
step: "COMMIT"
---

# T11 — Measure input response and compare chase timing

## Place in the sequence

- **Blocked by** [T9 — Document how to launch, play, and verify](./document-launch-and-controls.md).
- **Blocks** None.
- **Wave 9** Start after the listed prerequisites.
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

The timing trials verify responsive movement, continuous chase while waiting, and a measurable delay from a well-placed floor hole.

## Inlined context

> Movement response — At least 95% of sampled valid movement keypresses are reflected on screen within 100 ms on each target platform — On each platform, time 40 discrete movement keypresses on a clear route, covering horizontal movement and climbing. Measure from keypress to the visible move.
>
> — `spec.md §6, Movement response, abridged` · [Full text](../spec.md#6-non-functional-requirements)

> While the Player waits, guards and holes keep advancing. Verify cross-height pursuit, timing of empty closure, and safe crossing over a trapped guard until escape.
>
> — `sad.md §6, Pursue the Player and resolve floor holes, abridged` · [Full text](../sad.md#pursue-the-player-and-resolve-floor-holes)

> Compare escape routes with a turn and ladder and compare pursuit with and without left and right burns on both operating systems.
>
> — `sad.md §11, Guard movement and hole timing, abridged` · [Full text](../sad.md#11-risks-and-technical-debt)

> **Chosen** — search the board at each guard move. Reuse platform and ladder geometry checks and block cells occupied by another guard. Consider neighboring cells in fixed left, right, up, down order. First search for a route without entering an open hole. If that search fails, search again with eligible unoccupied holes treated as supported crossings for planning only. Follow that route as far as its first hole, which traps the guard when entered. Move one cell per due guard action and recompute from the current board for each action. If neither search finds a route, wait for the next guard action.
>
> — `adr/0002-search-current-traversal-for-guards.md §Decision outcome, ADR-0002, verbatim` · [Full text](../adr/0002-search-current-traversal-for-guards.md#decision-outcome)

> **Chosen** — read-only game view. The game resolves current level layers and status into one render input. The terminal owns glyph selection, clipping, controls, and layout. The game view exposes domain state without curses types.
>
> — `adr/0005-render-from-a-read-only-game-view.md §Decision outcome, ADR-0005, verbatim` · [Full text](../adr/0005-render-from-a-read-only-game-view.md#decision-outcome)

If a slice is insufficient or conflicts with the code, open its linked source and follow the full text.

## Data delta

No DB changes.

## API contract

> Each valid movement keypress or repeat moves the Player at most one cell. Guards and Floor hole timers continue during idle input. A pursuing Guard can use Ladders and intermediate Platforms. A trapped Guard can catch the Player again after escape.
>
> — `contracts/cli.md §Interactive input and output, CLI behavior, abridged` · [Full text](../contracts/cli.md#interactive-input-and-output)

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

## Checklist

- [ ] Capture 40 valid horizontal and climbing inputs per platform, including active guards on bundled maps. Record how many visible results arrive within 100 ms. `docs/features/lode-runner/gameplay-timing-results.md`
- [ ] Compare escape routes with a turn and ladder, and compare pursuits with no burn, a left burn, and a right burn. Record the selected guard interval, empty-hole lifetime, hold duration, and post-escape closure with the observations for each platform. `docs/features/lode-runner/gameplay-timing-results.md`

## Edge cases

| Case | Behaviour |
|---|---|
| A platform or measurement is unavailable | Leave that validation pending with a named blocker. |
| Response or chase pacing misses the target | Record the route, inputs, timing, and configuration so it can be corrected before release. |

## Definition of Done

- [ ] The macOS and Linux response trials record at least 38 of 40 valid moves appearing within 100 ms on each platform and the chase trials record the guard, empty-hole, hold, and post-escape timing comparisons.
- [ ] The inlined constraints hold.
- [ ] `python3 -m compileall -q terminal_runner tests` and `python3 -m unittest discover -s tests` pass for the applicable checkout.

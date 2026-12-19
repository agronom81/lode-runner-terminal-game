---
id: "T1"
title: "Parse and preflight the ordered level bundle"
layer: "app"
deps: []
acs: ["AC-02a"]
files_hint: ["terminal_runner/levels.py", "tests/test_levels.py"]
file: "docs/features/lode-runner/tasks/preflight-level-bundle.md"
blocks: ["T2", "T3"]
owner: "Implementation lead"
estimate: "4h"
context_budget: "M"
status: "done"
step: "COMMIT"
---

# T1 — Parse and preflight the ordered level bundle

## Place in the sequence

- **Blocked by** None.
- **Blocks** [T2 — Author three original level maps](./author-original-levels.md), [T3 — Create attempts and resolve Player traversal](./create-attempts-and-traverse.md).
- **Wave 1** Start from the upstream design.
- **Lane** Independent file set.

## Why (user story)

> **As a** Player\
> **I want** to launch from the README and quit using the displayed control\
> **So that** I can play when I have a few minutes and return to my terminal.
>
> — `spec.md §4, US-01, verbatim` · [Full text](../spec.md#4-user-stories)

This task prepares all three definitions and gives startup a level-specific failure to report.

## Inlined context

> It adds an ordered sequence of three original levels.
>
> — `spec.md §1, Committed approach, abridged` · [Full text](../spec.md#1-context)

> Read and validate bundled files according to the explicit play order. Return ordered immutable level definitions with stable filename-stem IDs, or a failure naming the affected level.
>
> — `sad.md §5, terminal_runner/levels.py, abridged` · [Full text](../sad.md#5-building-block-view)

> Once the terminal prerequisite is met, read all bundled maps in play order. Any missing or invalid map stops startup before curses. Validate UTF-8, rectangular dimensions, supported symbols, exactly one start and exit, and at least one chest.
>
> — `sad.md §6, Start, play, and quit, abridged` · [Full text](../sad.md#start-play-and-quit)

> **Chosen** — immutable definitions and separate attempt state. The loader owns the starting representation and the game owns the changing entities and overlays. Replacing the attempt recreates actor state, chests, holes, and deadlines together. The current level index stays in the Session.
>
> — `adr/0003-keep-level-definitions-immutable.md §Decision outcome, ADR-0003, verbatim` · [Full text](../adr/0003-keep-level-definitions-immutable.md#decision-outcome)

> **Chosen** — retain parsed definitions from preflight. The entry point passes the loader's complete validated result into the Session before entering curses. Advancing and retrying require no later filesystem reads or parsing.
>
> — `adr/0004-retain-preflighted-level-definitions.md §Decision outcome, ADR-0004, verbatim` · [Full text](../adr/0004-retain-preflighted-level-definitions.md#decision-outcome)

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

## Checklist

- [ ] Implement parsing and full-bundle loading. Declare the three expected filenames in play order and use their stems as IDs. Return ordered immutable definitions or an error carrying the affected level ID. `terminal_runner/levels.py`
- [ ] Use temporary bundles for valid definitions, input validation, and failure on a later map. Keep the test independent of authored layouts. `tests/test_levels.py`

## Edge cases

| Case | Behaviour |
|---|---|
| A later file is missing, unreadable, or malformed | Loading fails with that level ID and yields no partial sequence. |
| Empty, ragged, undecodable, or unknown-symbol map | Validation rejects it before returning a definition. |
| Duplicate or absent start or exit, or no chest | Validation rejects the map. |

## Definition of Done

- [ ] The test_preflights_ordered_bundle and test_identifies_invalid_level unittest cases pass for ordered immutable definitions and malformed, missing, and unreadable maps.
- [ ] The inlined constraints hold.
- [ ] `python3 -m compileall -q terminal_runner tests` and `python3 -m unittest discover -s tests` pass for the applicable checkout.

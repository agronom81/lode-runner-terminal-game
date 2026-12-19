---
status: Accepted
owner: "Project owner"
reviewers: ["Project owner"]
updated_at: "2026-12-19"
feature_size: "M"
ticket: ""
---

# 0005 — Render from a read-only game view

- **Status:** Accepted
- **Date:** 2026-12-19
- **Deciders:** Project owner (delegated approval), Codex

## Context

The display needs a coherent map and status after commands, guard movement, retries, and level transitions. The rules and terminal adapter have separate responsibilities within the same process.

## Decision drivers

- Display distinguishable map objects, remaining chests, and session completion. [Specification AC-03, AC-04, and AC-12](../spec.md#5-acceptance-criteria)
- Keep the layout inside the supported terminal dimensions. [Specification §6](../spec.md#6-non-functional-requirements)
- Keep curses and presentation out of the rules. [Project ADR 0002](../../../adr/0002-separate-game-and-terminal.md)

## Considered options

1. **Read-only game view.** Expose the renderable state and status as a coherent projection of the current Session from the game module.
2. **Read-only accessors on the live session.** Have the terminal adapter query the level, actors, and attempt status separately after each update, using rule-owned accessors.

## Decision outcome

**Chosen** — read-only game view. The game resolves current level layers and status into one render input. The terminal owns glyph selection, clipping, controls, and layout. The game view exposes domain state without curses types.

## Consequences

**Positive**

- The adapter renders one coherent state after a restart or advancement.
- Domain tests can inspect the state that will be presented without initializing curses.

**Negative**

- Constructing a view adds work per refresh. Verify keypress-to-screen response in the target terminals.

**Neutral**

- Rendering remains synchronous within the process. The view is an internal Python contract.

## Links

- [Specification](../spec.md)
- [Solution strategy](../sad.md#4-solution-strategy)
- [Elapsed active time](0001-advance-gameplay-by-elapsed-active-time.md)

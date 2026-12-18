---
status: Accepted
owner: "Project owner"
reviewers: []
updated_at: "2026-12-18"
feature_size: ""
ticket: ""
---

# 0002 — Separate the game rules from the terminal adapter

- **Status:** Accepted
- **Date:** 2026-12-18
- **Deciders:** Project owner, Codex

## Context

The player uses the keyboard, and guards move in real time during the session. Tests of movement, collisions, and level restarts must be reproducible.

## Decision drivers

- Use consistent rules and predictable controls on both target platforms. [Brief, §6](../idea-brief.md#6-risks)
- Test game rules with controlled timing and predefined commands. [Architecture map](../architecture-map.md#module-inventory)

## Considered options

1. **One module for the game loop and rendering.** Requires fewer initial files, while tests of game rules must simulate terminal input and timing.
2. **A game rules module and a separate terminal adapter.** Requires an explicit interface for commands and state so each part can be tested independently.

## Decision outcome

**Chosen:** Separate modules in one Python package. `__main__.py` connects the level loader, game rules, and terminal adapter. `terminal.py` maps keystrokes to game commands, measures elapsed time for each step, and renders the state. `game.py` receives loaded level data, commands, and elapsed time through direct Python calls.

## Consequences

**Positive**
- `unittest` can test a game step with a specified command and elapsed time without a terminal.

**Negative**
- Changes to controls or rendering data may require updates to both the game rules and the adapter.

**Neutral**
- A separate end-to-end test verifies startup and exit through a pseudoterminal.

## Links

- [Game brief](../idea-brief.md#7-recommendation)
- [Architecture map](../architecture-map.md#module-inventory)
- [ADR 0001](0001-python-curses.md)
- [ADR 0003](0003-text-levels-in-memory-sessions.md)

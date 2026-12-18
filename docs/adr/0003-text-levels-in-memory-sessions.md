---
status: Accepted
owner: "Project owner"
reviewers: []
updated_at: "2026-12-18"
feature_size: ""
ticket: ""
---

# 0003 — Store levels as text maps and keep session state in memory

- **Status:** Accepted
- **Date:** 2026-12-18
- **Deciders:** Project owner, Codex

## Context

The player can complete multiple original levels in a single run. Restarting a level restores its initial state. Exiting the process ends the session.

## Decision drivers

- Make level maps editable and their changes visible in Git. [Brief, §§5 and 7](../idea-brief.md#5-out-of-scope)
- Restore a reproducible initial state when restarting a level. [Brief, §7](../idea-brief.md#7-recommendation)

## Considered options

1. **A UTF-8 text grid with in-memory session state.** The map layout is visible directly in the file.
2. **JSON with cell rows and metadata, with in-memory session state.** Provides separate metadata fields and adds syntax to manual map editing.

## Decision outcome

**Chosen:** UTF-8 text maps in `terminal_runner/assets/levels/`. The filename without its extension serves as the stable ID, and the loader explicitly defines the level order. The loader includes the level name in read and format errors. The game module initializes the session state from the original map and restores that state when a level restarts.

## Consequences

**Positive**
- The author can edit maps in a regular text editor and see which cells changed in Git.
- The bundled files are sufficient to run the game. No save schema or migrations are required.

**Negative**
- If levels later need complex metadata, the format will need to expand or use a companion file.

**Neutral**
- The game specification defines the allowed cell characters and validation rules for full level maps.

## Links

- [Game brief](../idea-brief.md#7-recommendation)
- [Architecture map](../architecture-map.md#datastores)
- [ADR 0002](0002-separate-game-and-terminal.md)

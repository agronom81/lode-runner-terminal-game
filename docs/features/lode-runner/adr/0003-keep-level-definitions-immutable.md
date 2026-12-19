---
status: Accepted
owner: "Project owner"
reviewers: ["Project owner"]
updated_at: "2026-12-19"
feature_size: "M"
ticket: ""
---

# 0003 — Keep level definitions immutable

- **Status:** Accepted
- **Date:** 2026-12-19
- **Deciders:** Project owner (delegated approval), Codex

## Context

Each retry restores the complete starting arrangement. Progress through the sequence belongs to the Session, while collected chests, moved guards, and burned floor belong to the current attempt.

## Decision drivers

- Rebuild the current level after a catch or fall while retaining earlier completed levels. [Specification AC-09 and AC-09b](../spec.md#5-acceptance-criteria)
- Keep the bundled starting arrangement available without persistent progress or save migrations. [Project ADR 0003](../../../adr/0003-text-levels-in-memory-sessions.md)

## Considered options

1. **Immutable definitions and separate attempt state.** Reuse the parsed definition for each attempt and project remaining chests, actors, and floor holes onto a stable layout.
2. **Immutable definitions and a copied mutable grid.** Clone the initial grid on each attempt and update the working cells while tracking timers and session progress separately.

## Decision outcome

**Chosen** — immutable definitions and separate attempt state. The loader owns the starting representation and the game owns the changing entities and overlays. Replacing the attempt recreates actor state, chests, holes, and deadlines together. The current level index stays in the Session.

## Consequences

**Positive**

- The same definition is shared across retries and can be reused in deterministic tests.
- A reset replaces one attempt rather than undoing changes written into terrain.

**Negative**

- Movement queries and rendering must resolve current overlays over the base layout. Keep resolution in the rules so it remains consistent.

**Neutral**

- The bundled file format stays the agreed UTF-8 text grid.

## Links

- [Specification](../spec.md)
- [Solution strategy](../sad.md#4-solution-strategy)
- [Startup preparation](0004-retain-preflighted-level-definitions.md)

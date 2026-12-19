---
status: Accepted
owner: "Project owner"
reviewers: ["Project owner"]
updated_at: "2026-12-19"
feature_size: "M"
ticket: ""
---

# 0002 — Search current traversal for guards

- **Status:** Accepted
- **Date:** 2026-12-19
- **Deciders:** Project owner (delegated approval), Codex

## Context

Guards must pursue the Player along connected platforms and ladders. Burning a floor hole changes what a guard encounters on an otherwise traversable route.

## Decision drivers

- Follow connected routes across platform heights. [Specification AC-06a](../spec.md#5-acceptance-criteria)
- Apply live hole behavior during pursuit. [Specification AC-07–AC-07b](../spec.md#5-acceptance-criteria)
- Keep movement responsive at the supported terminal size. [Specification §6](../spec.md#6-non-functional-requirements)

## Considered options

1. **Search the board at each guard move.** The rules enumerate legal neighboring cells from the current board and search for a shortest route using breadth-first search, which checks nearer cells first.
2. **Precompute static traversal links when preparing a level.** Store platform and ladder connections with the definition, then apply hole and guard occupancy changes during route queries.

## Decision outcome

**Chosen** — search the board at each guard move. Reuse platform and ladder geometry checks and block cells occupied by another guard. Consider neighboring cells in fixed left, right, up, down order. First search for a route without entering an open hole. If that search fails, search again with eligible unoccupied holes treated as supported crossings for planning only. Follow that route as far as its first hole, which traps the guard when entered. Move one cell per due guard action and recompute from the current board for each action. If neither search finds a route, wait for the next guard action.

## Consequences

**Positive**

- The loader can return validated level data without also exporting traversal links.
- Pursuit observes current terrain and actor positions without maintaining a second representation of the routes.

**Negative**

- Each due guard move can search a substantial part of the level. Verify movement response with guards active on the bundled maps.

**Neutral**

- A future implementation can precompute unchanged geometry if measurement justifies it, while preserving the guard and hole rules.

## Links

- [Specification](../spec.md)
- [Solution strategy](../sad.md#4-solution-strategy)
- [Immutable level definitions](0003-keep-level-definitions-immutable.md)

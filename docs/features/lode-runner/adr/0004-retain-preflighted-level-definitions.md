---
status: Accepted
owner: "Project owner"
reviewers: ["Project owner"]
updated_at: "2026-12-19"
feature_size: "M"
ticket: ""
---

# 0004 — Retain preflighted level definitions

- **Status:** Accepted
- **Date:** 2026-12-19
- **Deciders:** Project owner (delegated approval), Codex

## Context

A missing or invalid map anywhere in the sequence must stop launch before gameplay. Later levels need to open immediately from their own starting arrangements.

## Decision drivers

- Identify the affected level during launch. [Specification AC-02a](../spec.md#5-acceptance-criteria)
- Advance immediately to the next bundled level after a successful exit. [Specification AC-11](../spec.md#5-acceptance-criteria)
- Keep filename-stem IDs and the explicit play order in the loader. [Project ADR 0003](../../../adr/0003-text-levels-in-memory-sessions.md)

## Considered options

1. **Retain parsed definitions from preflight.** Decode, validate, and parse the full ordered bundle once. Pass the retained definitions to the Session.
2. **Retain validated source from preflight.** Read and validate all maps at startup, retain the verified text in memory, and construct the parsed definition for each level when it becomes active.

## Decision outcome

**Chosen** — retain parsed definitions from preflight. The entry point passes the loader's complete validated result into the Session before entering curses. Advancing and retrying require no later filesystem reads or parsing.

## Consequences

**Positive**

- Startup and in-session validation use the same prepared data.
- Progression stays independent of filesystem changes during the Session.

**Negative**

- Every parsed definition is resident from launch, even if the Player quits on the first level.

**Neutral**

- Updating a shipped map affects the next Session.

## Links

- [Specification](../spec.md)
- [Solution strategy](../sad.md#4-solution-strategy)
- [Immutable level definitions](0003-keep-level-definitions-immutable.md)

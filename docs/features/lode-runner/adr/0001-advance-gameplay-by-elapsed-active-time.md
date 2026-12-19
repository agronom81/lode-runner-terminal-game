---
status: Accepted
owner: "Project owner"
reviewers: ["Project owner"]
updated_at: "2026-12-19"
feature_size: "M"
ticket: ""
---

# 0001 — Advance gameplay by elapsed active time

- **Status:** Accepted
- **Date:** 2026-12-19
- **Deciders:** Project owner, Codex

## Context

A session advances while the Player waits for input. Guards pursue the Player and floor holes close according to gameplay time. When the terminal is too small, those timers pause and the current attempt resumes after a resize.

## Decision drivers

- Keep input responsive and preserve one move per valid keypress. [Specification AC-03b and §6](../spec.md#6-non-functional-requirements)
- Advance guards and holes during idle time and pause on undersized terminals. [Specification AC-01a, AC-06 and AC-07a](../spec.md#5-acceptance-criteria)
- Keep game rules testable with caller-supplied time and commands. [Project ADR 0002](../../../adr/0002-separate-game-and-terminal.md)

## Considered options

1. **Elapsed active time.** Measure elapsed time with a monotonic clock, read input with a bounded wait, and have the rules process gameplay deadlines against elapsed active time.
2. **Fixed simulation steps.** Accumulate active time in the adapter and invoke the rules in equal increments. An accumulated remainder carries into the next update.

## Decision outcome

**Chosen** — elapsed active time. The adapter forwards individual commands when read and wakes often enough to update during idle play. The rules process deadlines in chronological order. At equal timestamps they resolve empty-hole closures, guard escapes, the Player command, and active guard movements in that order. A fall or catch interrupts that sequence, and successful exit completion is evaluated after it. The adapter suspends gameplay while the terminal is too small and uses a fresh clock baseline when resuming. Elapsed active time preserves independent guard and hole periods and avoids quantizing movement to a simulation step.

## Consequences

**Positive**

- Individual commands can be processed immediately.
- Deterministic tests can advance rules across any specific deadline without waiting on a clock.

**Negative**

- A delayed update may cover several deadlines. Tests must cover simultaneous deadlines, Player commands, captures, and attempt transitions.
- The input wake-up policy and visible response require platform verification.

**Neutral**

- Guard pacing and hole durations remain playtesting decisions tracked in [Specification §8](../spec.md#8-open-questions).

## Links

- [Specification](../spec.md)
- [Solution strategy](../sad.md#4-solution-strategy)

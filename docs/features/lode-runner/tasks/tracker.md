# Tracker — lode-runner

`implement` tracks **Status** and **Step** as work proceeds.

- **Status** `todo` · `in_progress` · `blocked` · `review` · `done`
- **Step** `SELECT` · `RED` · `GREEN` · `REFACTOR` · `GATE` · `REVIEW` · `COMMIT` (— before the task starts)
- A blocked row records the reason in **Step**.

| # | Task | Layer | Owner | Estimate | Blocked by | Status | Step |
|---|---|---|---|---|---|---|---|
| T1 | [Parse and preflight the ordered level bundle](./preflight-level-bundle.md) | app | Implementation lead | 4h | — | done | COMMIT |
| T2 | [Author three original level maps](./author-original-levels.md) | app | Implementation lead | 5h | T1 | done | COMMIT |
| T3 | [Create attempts and resolve Player traversal](./create-attempts-and-traverse.md) | app | Implementation lead | 5h | T1 | done | COMMIT |
| T4 | [Collect chests and advance the session](./collect-chests-and-advance.md) | app | Implementation lead | 4h | T3 | done | COMMIT |
| T5 | [Advance active time and pursue the Player with guards](./schedule-guard-pursuit.md) | app | Implementation lead | 7h | T4 | done | COMMIT |
| T6 | [Burn floor holes and resolve guard traps](./resolve-floor-hole-traps.md) | app | Implementation lead | 7h | T5 | done | COMMIT |
| T7 | [Render and drive gameplay through curses](./drive-curses-gameplay.md) | ports | Implementation lead | 7h | T6 | done | COMMIT |
| T8 | [Wire startup preflight and the gameplay adapter](./wire-cli-startup.md) | ports | Implementation lead | 5h | T2, T7 | done | COMMIT |
| T9 | [Document how to launch, play, and verify](./document-launch-and-controls.md) | docs | Implementation lead | 2h | T8 | done | COMMIT |
| T10 | [Record complete release playthroughs](./verify-release-playthroughs.md) | tests | Implementation lead | 5h | T9 | done | COMMIT |
| T11 | [Measure input response and compare chase timing](./verify-gameplay-timing.md) | tests | Implementation lead | 4h | T9 | done | COMMIT |
| T12 | [Add the Expedition campaign and expand gameplay rules](./expedition-campaign-and-gameplay.md) | app | Implementation lead | — | T9 | done | COMMIT |

**Total** 12 tasks with 55 estimated hours across the 11 estimated tasks.

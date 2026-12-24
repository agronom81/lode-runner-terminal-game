# Epic — lode-runner

**Spec** [spec.md](../spec.md) · **Design** [sad.md](../sad.md) · **CLI contract** [cli.md](../contracts/cli.md) · **ADRs** [adr/](../adr/)

## Goal

Ship a terminal game with three original levels that the Player can launch from the README and finish in one session. The Player can traverse platforms and ladders, collect chests, delay guards with floor holes, retry a level, and return to a usable terminal by pressing `q`.

## Scope

- **In** Bundled UTF-8 maps and preflight, in-memory gameplay, the curses CLI, automated checks, README updates, and macOS and Linux release playtests.
- **Out** Standalone executable packaging, Windows, replicas of existing game assets, and persistent saves.

## Task map

```mermaid
flowchart LR
    T1["T1 Parse and preflight the ordered level bundle"]
    T2["T2 Author three original level maps"]
    T3["T3 Create attempts and resolve Player traversal"]
    T4["T4 Collect chests and advance the session"]
    T5["T5 Advance active time and pursue the Player with guards"]
    T6["T6 Burn floor holes and resolve guard traps"]
    T7["T7 Render and drive gameplay through curses"]
    T8["T8 Wire startup preflight and the gameplay adapter"]
    T9["T9 Document how to launch, play, and verify"]
    T10["T10 Record complete release playthroughs"]
    T11["T11 Measure input response and compare chase timing"]
    T12["T12 Add the Expedition campaign and expand gameplay rules"]
    T1 --> T2
    T1 --> T3
    T3 --> T4
    T4 --> T5
    T5 --> T6
    T6 --> T7
    T2 --> T8
    T7 --> T8
    T8 --> T9
    T9 --> T10
    T9 --> T11
    T9 --> T12
```

T2 and T3 can start in parallel after T1. T8 joins the original map bundle with the gameplay adapter. T10 and T11 can run independently after T9.

## Tasks

Track status in [tracker.md](./tracker.md). The execution engine reads [tasks.json](../tasks.json).

| # | Task | Layer | Blocked by | DoD |
|---|---|---|---|---|
| T1 | [Parse and preflight the ordered level bundle](./preflight-level-bundle.md) | app | — | The test_preflights_ordered_bundle and test_identifies_invalid_level unittest cases pass for ordered immutable definitions and malformed, missing, and unreadable maps. |
| T2 | [Author three original level maps](./author-original-levels.md) | app | T1 | The test_bundled_levels_preflight_in_order unittest case passes for three original maps with layouts sized for the minimum viewport. |
| T3 | [Create attempts and resolve Player traversal](./create-attempts-and-traverse.md) | app | T1 | The test_player_traversal, test_unsupported_step_restarts_attempt, and test_fresh_session_starts_on_first_level unittest cases pass with terminal-free fixtures. |
| T4 | [Collect chests and advance the session](./collect-chests-and-advance.md) | app | T3 | The test_chest_collection_and_locked_exit and test_session_advances_through_final_exit unittest cases pass for exit availability, ordered advancement, and stable completion. |
| T5 | [Advance active time and pursue the Player with guards](./schedule-guard-pursuit.md) | app | T4 | The test_idle_guard_pursuit_across_heights, test_player_can_widen_gap, test_guard_deadlines_in_order, and test_catch_at_exit_restarts_current_level unittest cases pass. |
| T6 | [Burn floor holes and resolve guard traps](./resolve-floor-hole-traps.md) | app | T5 | The test_burn_targets, test_hole_route_preference_and_trap, test_empty_hole_closes, test_guard_escape, and test_retry_discards_traps_and_timers unittest cases pass. |
| T7 | [Render and drive gameplay through curses](./drive-curses-gameplay.md) | ports | T6 | The test_renders_game_view, test_one_command_per_key, test_undersize_pauses_active_time, and test_completion_survives_resize_and_quits unittest cases pass. |
| T8 | [Wire startup preflight and the gameplay adapter](./wire-cli-startup.md) | ports | T2, T7 | The test_help_without_a_terminal, test_noninteractive_launch_fails, test_invalid_later_level_fails_before_curses, and test_interactive_session_quits_with_q smoke cases pass through the entry point. |
| T9 | [Document how to launch, play, and verify](./document-launch-and-controls.md) | docs | T8 | A README launch smoke check reproduces the documented command, controls, minimum size, and quit behavior, and the README verification commands pass. |
| T10 | [Record complete release playthroughs](./verify-release-playthroughs.md) | tests | T9 | The macOS and Linux full-sequence playtests record Python 3.11 results at 80 by 24, no-burn routes, later-level retries, and a median of at most 10 minutes across the first three complete runs. |
| T11 | [Measure input response and compare chase timing](./verify-gameplay-timing.md) | tests | T9 | The macOS and Linux response trials record at least 38 of 40 valid moves appearing within 100 ms on each platform and the chase trials record the guard, empty-hole, hold, and post-escape timing comparisons. |
| T12 | [Add the Expedition campaign and expand gameplay rules](./expedition-campaign-and-gameplay.md) | app | T9 | A seeded rules-engine session completes all 153 levels, every map fits the minimum terminal size, and the verification suite passes. |

## Risks / Hard rules

> Terminal fit — Every bundled level is playable at 80 columns by 24 rows, with the map, status, and controls visible — Complete the sequence at that terminal size on both target platforms.
> Movement response — At least 95% of sampled valid movement keypresses are reflected on screen within 100 ms on each target platform — On each platform, time 40 discrete movement keypresses on a clear route, covering horizontal movement and climbing. Measure from keypress to the visible move.
> Compatibility — One documented launch command works on macOS and Linux with Python 3.11, the minimum supported version — Play the full sequence from the README on macOS and Linux using Python 3.11.
>
> — `spec.md §6, Terminal fit, Movement response, Compatibility, abridged` · [Full text](../spec.md#6-non-functional-requirements)

> Validate resize and response on both platforms. Verify a no-burn completion route for each map. Resolve guard pace and floor-hole durations during implementation and confirm them during platform playtesting.
>
> — `sad.md §11, Release risks and timing, abridged` · [Full text](../sad.md#11-risks-and-technical-debt)

> Process gameplay in chronological order. For a shared timestamp, resolve empty-hole closures, guard escapes, the Player command, and active guard moves in that order. A catch or fall interrupts the timestamp. Confirm completion only after catch resolution.
>
> — `adr/0001-advance-gameplay-by-elapsed-active-time.md §Decision outcome, ADR-0001, abridged` · [Full text](../adr/0001-advance-gameplay-by-elapsed-active-time.md#decision-outcome)

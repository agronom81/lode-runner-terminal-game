---
status: Draft
owner: "Project owner"
reviewers: ["Project owner"]
updated_at: "2026-12-19"
feature_size: "M"
---

# Test plan — lode-runner

Verify the three original bundled levels through the [specification](spec.md#5-acceptance-criteria), [runtime flows](sad.md#6-runtime-view), and [CLI contract](contracts/cli.md).

## Levels

| Level | Scope | Strategy |
|---|---|---|
| unit | Movement, pursuit, floor holes, and attempt transitions | Run the game rules with fresh in-memory maps, explicit commands, and controlled elapsed time. |
| integration | The map loader and terminal adapter at their operating system boundaries | Use real files in a temporary application copy and a fresh pseudoterminal for each interactive case. |
| contract | Documented command, startup diagnostics, and process exit behavior | Exercise the actual entry point and compare streams and outcomes to the CLI contract. |
| e2e | Player flows through the documented entry point | Play through the actual terminal interface using displayed bindings and bundled levels. Use dedicated maps to make targeted terminal scenarios reproducible. |
| load | Sampled keypress-to-screen latency | Apply a fixed paced input workload and measure the visible response on each target platform. |

## AC coverage

| AC (spec.md §5) | Test name | Level | Expected outcome |
|---|---|---|---|
| AC-01 | First level opens with controls and quit restores the terminal | e2e | Launch at the minimum supported size on each target platform. The first level is playable, its controls are visible, and quitting restores the host terminal's settings. |
| AC-01a | Undersized launch waits for a playable terminal | integration | At 79 × 24 and 80 × 23, the size requirement appears as space permits. Gameplay commands do not move the Player or advance the attempt. Resizing to 80 × 24 starts the first attempt in its initial state. |
| AC-01a | Resizing pauses an attempt and preserves gameplay deadlines | integration | Shrink during an attempt with a guard and an open hole. Wait longer than the relevant deadlines and send a movement key. Resize back and observe the same attempt, positions, and hole with only active time counted toward deadlines. |
| AC-01a | Quit works while the terminal is undersized | integration | Press the quit key at the startup size notice and in a separate run after shrinking an active terminal. Both runs exit successfully and restore terminal settings. |
| AC-02 | Noninteractive input or output produces a startup diagnostic | contract | Redirect standard input and standard output independently. Each case fails before play with a plain-language interactive-terminal prerequisite on standard error. |
| AC-02a | Missing bundled map aborts startup and identifies the level | integration | Remove a later level from a disposable copy. Startup fails before showing any playable frame and reports the affected filename stem on standard error. |
| AC-02a | Invalid bundled map aborts startup and identifies the level | integration | Replace one bundled map per case with a malformed map from the fixture matrix. Each case fails before play and reports the affected filename stem on standard error. |
| AC-02a | Each bundled level has a playable completion route | e2e | Complete the three original maps on each target platform. Demonstrate a route on every map without burning a hole. |
| AC-03 | Movement follows a clear platform and connected ladder | unit | Valid left, right, up, and down commands move the Player one cell in the requested direction. |
| AC-03 | Playable terminal shows distinct map features | integration | Identify floor, ladder, chest, exit, and guard glyphs in a visible game frame. Burn a hole and verify its glyph is distinguishable from intact floor and the other features. |
| AC-03a | Ladder entry and exit require a traversable supported destination | unit | Enter and leave both ladder ends in both vertical directions where the route permits. Block solid or unsupported destinations and vertically adjacent pairs without a ladder. |
| AC-03b | Each delivered movement key or repeat moves once | integration | Send individual movement keys and a repeat sequence on a clear route. Each delivered valid key moves one cell. During subsequent idle input the Player stays in place while the guard continues moving. |
| AC-04 | A collected chest disappears and the count decreases once | unit | Collect a chest and revisit its cell. The chest is removed, its count is decremented once, and collecting the last chest makes the exit available. |
| AC-04 | Display signals exit availability at zero chests | integration | Collect the final chest while away from the exit. The map loses its chest glyph and the status shows zero chests and an available exit. |
| AC-05 | Reaching the exit with chests remaining keeps the same level active | e2e | Walk to the exit before collecting all chests and observe the same level and a visible positive remaining count. |
| AC-06 | Player can gain distance and an idle guard keeps pursuing | unit | Send movement commands while advancing active time on a clear stretch. The gap widens while the Player moves. With no further movement command the Player stays still and the guard closes the gap. |
| AC-06a | Guard pursues across ladders and an intermediate platform | unit | With the Player idle at another height, the guard follows the connected route using a ladder and crossing an intermediate platform. |
| AC-07 | Left and right burns open a crossable hole and delay a guard | unit | In mirrored cases, the selected diagonal floor opens, the Player crosses safely, and a guard that enters remains trapped until escape. The guard can pursue again and the floor returns to its prior state after the closure deadline. |
| AC-07a | An empty hole closes at its deadline | unit | The hole remains open just before its configured deadline and the original floor returns at the deadline without further input. |
| AC-07b | A trapped guard cannot catch a crossing Player and can catch after escape | unit | Crossing above the trapped guard preserves the attempt. After escape, guard contact catches the Player again. |
| AC-08 | Invalid left and right burns leave the attempt playable | unit | Outside-map targets, targets without intact floor, and targets blocked above by a map feature or guard leave the map unchanged. A subsequent valid command still works. |
| AC-09 | Catch restores a later level to its starting arrangement | unit | Collect a chest and open a hole in a later level before a guard catch. Restore the initial Player, guards, chests, chest count, floor, and attempt timers while retaining earlier completions. |
| AC-09 | Fall restores a later level to its starting arrangement | unit | Collect a chest and open a hole in a later level before an unsupported step. Restore the initial arrangement and timers while retaining earlier completions. |
| AC-09a | A catch at the exit wins over completion | unit | Reach an available exit at the timestamp of a guard catch. Restart that level without granting completion or advancing the sequence. |
| AC-09b | An unsupported edge step restarts immediately above a lower platform | unit | One horizontal command causes a restart during the same update even with a lower platform beneath the destination. |
| AC-09b | A reachable ladder and an open floor hole support an edge move | unit | Enter the reachable ladder and cross an open hole in separate cases. Both moves preserve the current attempt. |
| AC-10 | A new launch requires completing the sequence from its first level | e2e | Advance to a later bundled level and quit. Relaunch through the documented command and start at the first level with its initial arrangement. The next level becomes available only after the first is completed again. |
| AC-11 | Each safe nonfinal exit loads the next bundled level immediately | e2e | Complete levels one and two. Each exit immediately displays the next map in loader-defined order with that map's own initial Player, guards, floor, chests, and count. |
| AC-12 | Final completion remains visible until quit | e2e | Complete the third level. Observe the completion message through idle time and ordinary input. Verify it remains present as space permits through resize and returns in full when space is restored. Quit and verify terminal restoration. |

## Edge cases / error paths

| Trace | Case | Expected outcome |
|---|---|---|
| AC-01a | Both dimensions below minimum, a one-cell viewport, and restoration to exactly 80 × 24 | Pause or defer play and clip the size notice to available space. Accept quit and resume when both dimensions meet the minimum. |
| AC-02 | Either standard stream lacks a terminal | Fail before play and report the interactive-terminal prerequisite on standard error. |
| AC-02a | A later map is absent or cannot be read | Fail before play and identify that map by its filename stem. |
| AC-02a | Invalid UTF-8, an empty grid, a ragged row, an unsupported symbol, zero or multiple Player starts, zero or multiple exits, or zero chests | Fail before play and identify the malformed map for each input. |
| AC-06a | Guard and Player have no traversable connection | The guard waits for its next movement opportunity. |
| AC-07, AC-07b | Another guard blocks the escape cell, or the Player occupies it when escape is due | A blocking guard delays escape until the next guard interval and the hole stays open. A Player in the escape cell is caught when the trapped guard climbs out. |
| AC-08 | An already-open hole or non-floor target, or a target blocked above by a ladder, guard, chest, or exit | Ignore the burn and preserve the current attempt. |
| AC-09a | Exit arrival and catch share a timestamp | Restart the current level before awarding completion. |
| AC-10 | A prior process reached a later level | Start a new process at the first level, with later levels available only through fresh progression. |

## Test data

- Build small rectangular fixtures for platform and ladder movement, guard pursuit across heights, mirrored burns, blocked escape, timeout boundaries, catch and exit at the same timestamp, and restart after collecting a chest or burning a hole. Use the configured game timings and explicit elapsed time to exercise just-before and exact-deadline cases.
- For map failure and controlled interactive cases, create a fresh temporary application copy with a known valid map bundle on the real filesystem. Alter one named map per fault case and leave the other files valid. For release playthroughs, use the unmodified bundled maps.
- Launch interactive cases in fresh pseudoterminals with known dimensions and parent terminal settings. Read rendered screen state and compare terminal settings before launch and after exit. Use redirected process streams for noninteractive cases.
- Clean up per test. Discard in-memory state, close terminal descriptors and streams, wait for child processes to exit, and terminate a leftover child on failure before removing the temporary copy.

## NFR validation (load)

Use the repository's load-measurement tooling or an equivalent generic input driver to timestamp input and visible screen updates.

| NFR | Rate and duration | Measurement and threshold |
|---|---|---|
| Movement response | In a separate run on each target platform, deliver 2 discrete valid movement keys per second for a 20-second sampling window. Use a clear route that supports 20 horizontal and 20 climbing moves. | Time each input from keypress delivery to the first screen update showing the expected Player position. At least 38 of 40 moves appear within 100 ms on each platform independently. A missing move counts as a miss. |

### Terminal fit and compatibility

| NFR | Run and duration | Measurement and threshold |
|---|---|---|
| Terminal fit | Launch one full session at 80 × 24 on each target platform. Measure from launch through the completion display and quit. | Complete all three bundled levels on each platform. The map, status, and controls stay visible during play. |
| Compatibility | Run one full session from the documented command on each target platform at the minimum supported runtime version, 3.11. Measure from launch through quit. | On macOS and Linux, the same documented command opens the first level, all three levels complete, and quit restores a usable terminal. |

A single playthrough per platform can supply evidence for both rows. For the release metrics in [Specification §7](spec.md#7-metrics--kpis), record a launch result and a complete playthrough with a later-level restart per platform. Capture the first three successful full playthrough durations from launch to the completion message, including at least one run on each platform. The median target is 10 minutes or less. Record incomplete runs and restart counts separately.

## CI placement

- On every pull request on macOS and Linux, run the unit and contract suites, real-file startup failure cases, and short terminal integration checks.
- On scheduled or pre-release verification, run the full interactive playthroughs and response measurements on both target platforms. Record observed behavior and timings by platform and runtime version.

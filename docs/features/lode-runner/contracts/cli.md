# Terminal Runner CLI contract

This contract defines how the Player launches, plays, and quits one local session. The [architecture](../sad.md#4-solution-strategy) declares the CLI as the release interface.

## Invocation and exit status

Run from the repository root on macOS or Linux with Python 3.11 or later and `curses` available.

```sh
python3 -m terminal_runner
python3 -m terminal_runner --help
```

| Input or condition | Observable outcome | Exit status | Trace |
|---|---|---|---|
| Launch with interactive standard input and output and a valid bundle | Start at the first Level when the terminal is at least 80 columns by 24 rows. Show the map, status, and controls. | — | US-01 / AC-01, US-06 / AC-10 |
| Launch with `-h` or `--help` | Print usage and a description to standard output. Help works with redirected input or output. | `0` | Existing entry point and SAD §8 |
| Press `q` during play, at the size notice, or on the completion display | Return to the host terminal with its settings restored. | `0` | US-01 / AC-01, AC-01a, US-06 / AC-12 |
| Launch with non-interactive standard input or output | Explain on standard error that an interactive terminal is required. | `1` | US-01 / AC-02 and existing entry point |
| Any bundled Level is missing, unreadable, or invalid | Report a load failure on standard error with the affected Level ID. Exit before entering play. The ID is the filename stem. | Nonzero | US-01 / AC-02a and SAD §§5–8 |

The existing entry point also returns `2` with a usage diagnostic on standard error for an unknown argument, and `1` with a diagnostic on standard error if `curses` is unavailable or fails. It accepts no positional arguments. For example, launching with standard input redirected from `/dev/null` returns `1` and prints `Terminal Runner requires an interactive terminal.` to standard error.

## Interactive input and output

Movement and burn entries below describe actions. The terminal displays their bindings alongside `q`. The upstream artifacts leave the exact movement and burn bindings open.

| Input or condition | Observable outcome | Trace |
|---|---|---|
| Terminal is narrower than 80 columns or shorter than 24 rows | Wait before the first attempt, or pause the current attempt and its gameplay timers. Show the size requirement as space permits. Accept `q` and ignore gameplay input while paused. When the terminal meets both dimensions, start the first attempt or resume the same attempt without counting paused time. | US-01 / AC-01a |
| Move left or right | Move one cell on a traversable, supported route. Entering a reachable Ladder or crossing an open Floor hole is supported. Stepping into unsupported space restarts the attempt immediately, even if there is a lower Platform. A blocked move leaves the Player in place. | US-02 / AC-03, AC-03b, AC-09b, US-05 / AC-09b |
| Climb up or down | Move one cell in the same column when either endpoint is a Ladder and the destination is traversable and supported. Otherwise the Player stays in place. | US-02 / AC-03, AC-03a, AC-03b |
| No movement keypress, an unsupported key, or a repeated movement keypress | While play is active, Guards and Floor hole timers continue during idle input. Ignore unsupported keys. Each valid movement keypress or repeat moves the Player at most one cell. A Player making repeated valid moves can widen the gap on a clear Platform. Guards pursue across connected heights using Ladders and intermediate Platforms. A Guard waits if no route exists. | US-02 / AC-03b, US-04 / AC-03b, AC-06, AC-06a |
| Burn left or right | Open intact floor one row below and one column to the selected side when the cell above it is empty. Ignore the burn if the target is outside the map, lacks intact floor, or is blocked above. | US-04 / AC-07, AC-08 |
| A Floor hole opens or a Guard reaches one | The Player can cross safely. An empty hole closes on its deadline. A Guard prefers a route that avoids holes and becomes trapped if it enters an eligible hole. At escape time it waits and retries if another Guard occupies the cell above. If the Player occupies that cell, the escape causes a catch. A successful escape restores the Guard's ability to pursue and catch the Player and starts the floor's closure timer. | US-04 / AC-07, AC-07a, AC-07b, US-05 / AC-07b |
| Reach a Chest or the Exit | Remove a collected Chest and decrement the displayed remaining count once. A positive count keeps the Exit unavailable and the Level stays active. At zero the Exit becomes available. Reaching the available Exit completes the Level after catches at the same instant have been resolved. | US-03 / AC-04, AC-05, US-05 and US-06 / AC-09a |
| A Guard catches the Player, including at the Exit, or the Player falls from a Platform edge | Immediately redraw the current Level with its initial Player and Guard positions, Chests, count, floor, and timers restored. Keep earlier completions in this Session. | US-05 / AC-09, AC-09a, AC-09b |
| Safely complete a Level | Start the next bundled Level in order in its own starting arrangement. On the third completion, show the sequence completion message until `q`. Keep completion visible as space permits through resizes and restore the full message when space returns. A fresh launch starts again at the first Level. | US-06 / AC-09a, AC-10, AC-11, AC-12 |

While an attempt is visible, use distinct representations for the Platform, Ladder, Chest, Exit, Guard, and open Floor hole. Show the remaining Chest count and indicate when the Exit is available. The terminal also shows the controls during play. At the minimum size, the map, status, and controls fit on screen. The release target reflects at least 95% of sampled valid movement keypresses on screen within 100 ms on each target platform. [Specification AC-01, AC-03–05 and §6](../spec.md#6-non-functional-requirements)

## Bundled content validation

Preflight all three maps in loader-defined play order. Each map is a nonempty rectangular UTF-8 grid with exactly one `P` (Player start), one `E` (Exit), and at least one `C` (Chest). The other valid cells are `.` (empty), `#` (solid floor), `H` (Ladder), and `G` (Guard start). Solvability is verified by playtesting. [Specification AC-02a](../spec.md#ac-02a-us-01--error) and [SAD §8](../sad.md#8-crosscutting-concepts)

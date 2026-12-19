# Terminal Runner

Collect every chest and reach the exit in three original terminal platform levels. Cross platforms, climb ladders, and use temporary floor holes to slow pursuing guards.

## Run

From the repository root, use Python 3.11 or later with the standard library module `curses` on macOS or Linux. Open an interactive terminal at least **80 columns by 24 rows**.

```sh
python3 -m terminal_runner
```

For command-line help, run `python3 -m terminal_runner --help`.

## Play

| Key | Action |
|---|---|
| Left and right arrows or `a` and `d` | Move one cell along a platform |
| Up and down arrows or `w` and `s` | Climb one cell on a ladder |
| `z` and `x` | Burn one floor tile diagonally below you on the left or right |
| `q` | Quit from any screen |

`P` marks your position. `#` is floor, `H` is a ladder, `C` is a chest, and `E` is the exit. `G` is an active guard, `o` is an empty hole, and `g` is a hole holding a guard.

Collect every chest to open the exit. You can cross a hole safely while it holds a guard. Guards keep moving while you wait, and a guard that climbs out can catch you again. If a guard catches you or you step off a platform, the current level restarts with its original layout and chests. After the final exit, the completion screen stays visible until you press `q`.

If the terminal is too small, gameplay and timers pause. Enlarge the window to resume or press `q` to quit.

## Verify

```sh
python3 -m compileall -q terminal_runner tests
python3 -m unittest discover -s tests
```

The tests cover the bundled maps, game rules, controls, and terminal resize behavior. The launch tests use a pseudoterminal to verify startup, quitting, and restoration of terminal settings.

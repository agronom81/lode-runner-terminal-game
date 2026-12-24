# Terminal Runner

Collect every chest and reach the exit in 153 terminal platform levels. After Terraces, Longwalk, and Switchback, the Expedition campaign adds 150 maps with rope bridges, branching routes, and up to three pursuing guards.

## Run

From the repository root, use Python 3.11 or later with the standard library module `curses` on macOS or Linux. Open an interactive terminal at least **80 columns by 24 rows**.

```sh
python3 -m terminal_runner
```

For command-line help, run `python3 -m terminal_runner --help`.

## Play

| Key | Action |
|---|---|
| Left and right arrows or `a` and `d` | Move one cell along a platform or rope |
| Up and down arrows or `w` and `s` | Climb a ladder or press down to drop from a rope |
| `z` and `x` | Burn one floor tile diagonally below you on the left or right |
| `q` | Quit from any screen |

Collect every piece of gold to open the exit and reveal any exit ladders. Guards can carry gold and drop it on a floor or over a trap. You can cross a hole while it holds a guard. Holes last 4.5 seconds after digging, and a guard still inside when one closes respawns near the top. If a guard catches you, you fall out of the map, or a brick closes on you, the current level restarts. After the final exit, the completion screen stays visible until you press `q`.

In play, `o` marks a hole and `~` warns that it will soon close. A trapped guard is shown as `g` or `!` when it is ready to escape or the hole is closing.

If the terminal is too small, gameplay and timers pause. Enlarge the window to resume or press `q` to quit.

## Level files

Levels are rectangular UTF-8 maps in `terminal_runner/assets/levels/`. Each map has one player start, one exit, and at least one piece of gold.

| Symbol | Tile or marker |
|---|---|
| `.` | Empty space |
| `#` | Diggable brick |
| `X` | Indestructible concrete |
| `H` | Ladder |
| `L` | Ladder revealed after collecting all gold |
| `-` | Rope |
| `F` | False brick that characters fall through |
| `C` | Gold |
| `E` | Exit |
| `P` / `G` | Player / guard starting position |

## Verify

```sh
python3 -m compileall -q terminal_runner tests
python3 -m unittest discover -s tests
```

The tests cover the bundled maps, game rules, controls, and terminal resize behavior. The launch tests use a pseudoterminal to verify startup, quitting, and restoration of terminal settings.

---
status: current
mode: greenfield-bootstrap
updated_at: "2026-12-18"
reflects_commit: "8e11f96"
language: "Python 3.11+"
build_cmd: "python3 -m compileall -q terminal_runner tests"
test_cmd: "python3 -m unittest discover -s tests"
lint_cmd: ""
migration_tool: ""
frontend: "curses"
---

# Architecture map — terminal-runner

> Agreed target architecture for the terminal game scaffold. At the recorded commit, the repository contains the idea brief. The [scaffold plan](features/_scaffold/tasks.json) describes the implementation work.

## Stack

- Python 3.11+ and the standard library module `curses` handle keyboard input and screen output. Run `python3 -m terminal_runner` from the repository root. The game requires no additional packages at runtime. [ADR 0001](adr/0001-python-curses.md)
- The scaffold build checks that the Python modules compile. Tests use `unittest`, and GitHub Actions runs the checks on macOS and Linux. The scaffold has no dedicated linter. [Scaffold plan, S2 and S4](features/_scaffold/tasks.json)

## C4 — system as it is

The diagram shows the target architecture. The packages and level files belong to a single local application.

```mermaid
C4Container
    title Terminal Runner target architecture
    Person(player, "Player", "Launches the game in a terminal")
    System_Boundary(game, "Terminal Runner") {
        Container(app, "terminal_runner", "Python and curses", "Accepts commands, updates the game state, and renders frames")
        ContainerDb(level_files, "levels", "UTF-8 text files", "Stores the initial maps for original levels")
    }
    Rel(player, app, "Uses the keyboard to play and sees the game state in the terminal")
    Rel(app, level_files, "Reads the initial map when loading a level")
```

## Module inventory

| Module | Path | Layers | Wired at | Responsibility |
|---|---|---|---|---|
| `terminal_runner` | `terminal_runner/__main__.py` | Entry point | `python3 -m terminal_runner` | Parses arguments and starts the terminal session. |
| `terminal_runner.game` | `terminal_runner/game.py` | Game rules | `terminal_runner/terminal.py` | Advances the game state based on a command and a time step. |
| `terminal_runner.terminal` | `terminal_runner/terminal.py` | Terminal interface and game loop | `terminal_runner/__main__.py` | Reads keystrokes, measures elapsed time, advances the game, and renders the state. |
| `terminal_runner.levels` | `terminal_runner/levels.py`, `terminal_runner/assets/levels/` | Data loading | `terminal_runner/__main__.py` | Reads bundled maps, validates their format, and passes the initial level data to the game. |
| `tests` | `tests/` | Automated checks | `python3 -m unittest discover -s tests` | Tests game rules without a terminal and verifies startup through the normal entry point. |

## Conventions (cited — the rules a new feature must match)

- **Module wiring / registration.** The entry point connects the level loader, game state, and terminal loop. The game module receives the loaded level data. [ADR 0002](adr/0002-separate-game-and-terminal.md)
- **Error handling.** The loader includes the level name in read and format errors. The entry point reports startup failures with a short message to `stderr` and a nonzero exit code. The terminal wrapper restores the terminal state on exit. [ADR 0001](adr/0001-python-curses.md) · [ADR 0003](adr/0003-text-levels-in-memory-sessions.md)
- **IDs.** The filename without its extension is the stable ID for a level. The loader defines the play order separately. [ADR 0003](adr/0003-text-levels-in-memory-sessions.md)
- **Persistence / DB access.** The application reads level maps from files bundled with the package. The current session state lives in process memory. [ADR 0003](adr/0003-text-levels-in-memory-sessions.md)
- **Migrations.** The scaffold requires neither a database nor migrations. [ADR 0003](adr/0003-text-levels-in-memory-sessions.md)
- **Tests.** Tests call the game rules directly with a controlled time step. The startup check runs `python3 -m terminal_runner` in a pseudoterminal and ends the session with the quit key. [ADR 0002](adr/0002-separate-game-and-terminal.md) · [Scaffold plan, S2](features/_scaffold/tasks.json)
- **Inter-module communication.** Modules use direct Python calls. The terminal adapter passes game commands and elapsed time, then receives the state to render. [ADR 0002](adr/0002-separate-game-and-terminal.md)
- **UI / styling.** The terminal adapter handles the display of symbols and status information. [ADR 0001](adr/0001-python-curses.md) · [ADR 0002](adr/0002-separate-game-and-terminal.md)

## Datastores

| Store | Engine | Accessed via | Notes |
|---|---|---|---|
| Initial level maps | UTF-8 text files bundled with the package | `terminal_runner.levels` | Original maps that are read-only during gameplay. |
| Current session | Process memory | `terminal_runner.game` | Restarting a level restores its state from the initial map. |

## Frontend / UI foundation

- The terminal interface uses `curses`. The adapter in `terminal.py` owns the symbol mapping and rendering. The basic grid uses one monospace character per game cell. The specification will define the symbols, colors, and screen layouts. [ADR 0001](adr/0001-python-curses.md)
- The terminal loop maps keystrokes to game commands and renders the state from the game module. The scaffold provides the first example of launching and exiting through that adapter. [ADR 0002](adr/0002-separate-game-and-terminal.md) · [Scaffold plan, S1](features/_scaffold/tasks.json)

## Where things live / closest precedents

- Game rules and object behavior belong in `terminal_runner/game.py`. Their tests belong in `tests/`. [ADR 0002](adr/0002-separate-game-and-terminal.md)
- Keyboard and screen handling belong in `terminal_runner/terminal.py`. Level maps belong in `terminal_runner/assets/levels/`. [ADR 0002](adr/0002-separate-game-and-terminal.md) · [ADR 0003](adr/0003-text-levels-in-memory-sessions.md)

## Constraints & known tech-debt

- macOS and Linux are the target platforms for the first version. The README must list the exact launch command and minimum Python version. Completing the full sequence of levels on both platforms remains a game acceptance criterion. [Brief, §§5–7](idea-brief.md#5-out-of-scope)
- The scaffold verifies startup and exit. Gameplay pacing, real-time controls, and the full level format will be refined during specification and acceptance. [Brief, §§6–8](idea-brief.md#6-risks)

## Reconciliation with the authored architecture doc

There is no separate authored architecture document. The target architecture draws on the [game brief](idea-brief.md) and the decisions in [ADR 0001](adr/0001-python-curses.md), [ADR 0002](adr/0002-separate-game-and-terminal.md), and [ADR 0003](adr/0003-text-levels-in-memory-sessions.md).

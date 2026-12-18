# Project conventions

See the [architecture map](docs/architecture-map.md) for module responsibilities and decisions.

- Keep game rules and in-memory session state in `terminal_runner/game.py`. Receive commands and elapsed time as inputs so tests can exercise the rules without a terminal.
- Keep `curses`, key mapping, timing, and rendering in `terminal_runner/terminal.py`. Run the session through `curses.wrapper` so it restores terminal settings on exit.
- Load and validate bundled UTF-8 level maps in `terminal_runner/levels.py`. Use the filename stem as the stable level ID and define the play order in the loader.
- Wire modules together in `terminal_runner/__main__.py` and report startup failures to standard error with a nonzero exit code.
- Use `unittest` for automated checks. Follow the [README](README.md#verify) to compile the modules and run the tests.

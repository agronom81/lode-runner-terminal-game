"""Render the session and handle terminal input."""

from collections.abc import Callable
import curses
import time

from .game import Command, GameView, Session


MIN_HEIGHT = 24
MIN_WIDTH = 80
INPUT_WAIT_MS = 25
CONTROLS = "Arrows/WASD: move | Z/X: burn left/right | Press q to quit."
KEYS = {
    curses.KEY_LEFT: Command.LEFT,
    curses.KEY_RIGHT: Command.RIGHT,
    curses.KEY_UP: Command.UP,
    curses.KEY_DOWN: Command.DOWN,
    ord("a"): Command.LEFT,
    ord("d"): Command.RIGHT,
    ord("w"): Command.UP,
    ord("s"): Command.DOWN,
    ord("z"): Command.BURN_LEFT,
    ord("x"): Command.BURN_RIGHT,
}


def run_game(start: Callable[[], Session]) -> None:
    def play(screen: curses.window) -> None:
        # Keypad escape-sequence parsing has a separate wait from getch's timeout.
        escape_delay = curses.get_escdelay()
        try:
            curses.set_escdelay(min(escape_delay, INPUT_WAIT_MS))
            _play(screen, start)
        finally:
            curses.set_escdelay(escape_delay)

    curses.wrapper(play)


def _fits(size: tuple[int, int]) -> bool:
    height, width = size
    return height >= MIN_HEIGHT and width >= MIN_WIDTH


def _play(screen: curses.window, start: Callable[[], Session]) -> None:
    screen.timeout(INPUT_WAIT_MS)
    size = screen.getmaxyx()
    session = None
    view = None
    baseline = time.monotonic()
    while True:
        if _fits(size) and session is None:
            session = start()
            view = session.view()
            baseline = time.monotonic()
        _draw(screen, size, view)

        key = screen.getch()
        if key == ord("q"):
            return
        current_size = screen.getmaxyx()
        now = time.monotonic()
        if (
            session is not None and view is not None and not view.complete
            and _fits(size) and _fits(current_size)
        ):
            view = session.update(now - baseline, KEYS.get(key))
        baseline = now
        size = current_size


def _draw(screen: curses.window, size: tuple[int, int], view: GameView | None) -> None:
    height, width = size
    if view is not None and view.complete:
        message = "Sequence complete!" if width >= len("Sequence complete!") else "Complete!"
        lines = (message, "Press q to quit.")
    elif not _fits(size):
        lines = ("Resize to 80x24.", "Press q to quit.") if height != 1 else ("80x24 needed | q: quit",)
    elif view is not None:
        lines = _game_lines(view)
    else:
        return

    screen.erase()
    for row, line in enumerate(lines[:height]):
        # Writing to the bottom-right cell can raise a curses error.
        limit = width - (row == height - 1)
        if limit > 0:
            screen.addnstr(row, 0, line, limit)
    screen.refresh()


def _game_lines(view: GameView) -> tuple[str, ...]:
    grid = [list(row) for row in view.terrain]
    markers = (
        (view.holes, "o"), (view.closing_holes, "~"), (view.chests, "C"),
        ((view.exit,) if view.exit_visible else (), "E"), (view.guards, "G"),
        (view.trapped_guards, "g"),
        (view.escaping_guards | (view.trapped_guards & view.closing_holes), "!"),
        ((view.player,), "P"),
    )
    for positions, glyph in markers:
        for row, column in positions:
            grid[row][column] = glyph

    exit_state = "open" if view.exit_open else "locked"
    status = f"{view.level_id} | Chests: {view.remaining_chests} | Exit {exit_state}"
    return (status, *("".join(row) for row in grid), CONTROLS)

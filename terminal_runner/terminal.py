"""Render the scaffold session and handle terminal input."""

import curses


def run_session() -> None:
    curses.wrapper(_run)


def _run(screen: curses.window) -> None:
    while True:
        screen.erase()
        height, width = screen.getmaxyx()
        for row, line in enumerate(("Terminal Runner", "Press q to quit.")):
            if row < height and width > 1:
                screen.addnstr(row, 0, line, width - 1)
        screen.refresh()

        if screen.getch() == ord("q"):
            return

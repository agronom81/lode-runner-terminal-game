import curses
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from terminal_runner import terminal
from terminal_runner.game import Command


class Screen:
    def __init__(self, inputs=()):
        self.size = (24, 80)
        self.time = 0
        self.inputs = iter(inputs)
        self.frames = []

    def timeout(self, delay):
        self.delay = delay

    def getmaxyx(self):
        return self.size

    def getch(self):
        key, self.size, self.time = next(self.inputs)
        return key

    def erase(self):
        self.lines = {}

    def addnstr(self, row, column, text, limit):
        assert 0 <= row < self.size[0] and limit <= self.size[1] - column
        self.lines[row] = text[:limit]

    def refresh(self):
        self.frames.append(self.lines)


class TerminalTests(unittest.TestCase):
    def run_game(self, screen, start):
        self.assertTrue(hasattr(terminal, "run_game"), "Curses gameplay adapter is unimplemented")
        with (
            patch.object(terminal.curses, "wrapper", side_effect=lambda run, *args: run(screen, *args)),
            patch.object(terminal.time, "monotonic", side_effect=lambda: screen.time),
        ):
            terminal.run_game(start)

    def view(self, **overrides):
        fields = dict(
            complete=False, level_id="fixture", player=(0, 0), terrain=("...H...", "#######"),
            chests={(0, 1)}, exit=(0, 2), exit_open=False, remaining_chests=1,
            guards=((0, 4), (1, 6)), holes={(1, 5), (1, 6)}, trapped_guards={(1, 6)},
            closing_holes=set(), escaping_guards=set(), exit_visible=True,
        )
        return SimpleNamespace(**(fields | overrides))

    def test_renders_game_view(self):
        screen = Screen([(ord("q"), (24, 80), 0)])
        self.run_game(screen, lambda: SimpleNamespace(view=self.view))
        frame = screen.frames[0]
        self.assertIn("Chests: 1", frame[0])
        self.assertIn("locked", frame[0])
        self.assertEqual(frame[1], "PCEHG..")
        self.assertEqual(frame[2], "#####og")
        self.assertIn("Press q to quit.", frame[3])

    def test_renders_hole_and_guard_warnings_and_hides_exit_marker(self):
        screen = Screen([(ord("q"), (24, 80), 0)])
        view = self.view(closing_holes={(1, 5)}, escaping_guards={(1, 6)}, exit_visible=False)
        self.run_game(screen, lambda: SimpleNamespace(view=lambda: view))
        self.assertEqual(screen.frames[0][1], "PC.HG..")
        self.assertEqual(screen.frames[0][2], "#####~!")

    def test_one_command_per_key(self):
        size = (24, 80)
        screen = Screen([(curses.KEY_RIGHT, size, 1), (ord("d"), size, 1.5),
                         (ord("z"), size, 1.75), (-1, size, 2), (ord("q"), size, 3)])
        updates = []

        def update(elapsed, command):
            updates.append((elapsed, command))
            return self.view(exit_open=True, remaining_chests=0)

        self.run_game(screen, lambda: SimpleNamespace(view=self.view, update=update))
        self.assertEqual(updates, [(1, Command.RIGHT), (0.5, Command.RIGHT),
                                   (0.25, Command.BURN_LEFT), (0.25, None)])
        self.assertIn("open", screen.frames[-1][0])

    def test_undersize_pauses_active_time(self):
        small, large = (4, 20), (24, 80)
        screen = Screen([(ord("d"), small, 5), (curses.KEY_RESIZE, large, 6),
                         (ord("d"), large, 7), (curses.KEY_RESIZE, small, 20),
                         (ord("a"), small, 25), (curses.KEY_RESIZE, large, 30),
                         (-1, large, 31), (ord("q"), large, 32)])
        screen.size = small
        updates, starts = [], []

        def update(elapsed, command):
            updates.append((elapsed, command))
            return self.view()

        def start():
            starts.append(screen.time)
            return SimpleNamespace(view=self.view, update=update)

        self.run_game(screen, start)
        self.assertEqual(starts, [6])
        self.assertIn("80x24", screen.frames[0][0])
        self.assertEqual(updates, [(1, Command.RIGHT), (1, None)])

    def test_completion_survives_resize_and_quits(self):
        screen = Screen([(curses.KEY_RESIZE, (2, 12), 1),
                         (curses.KEY_RESIZE, (24, 80), 2), (ord("q"), (24, 80), 3)])
        self.run_game(screen, lambda: SimpleNamespace(view=lambda: self.view(complete=True)))
        self.assertIn("complete", screen.frames[0][0].lower())
        self.assertIn("complete", screen.frames[1][0].lower())
        self.assertEqual(screen.frames[0], screen.frames[2])

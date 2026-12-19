import unittest

from terminal_runner import game
from terminal_runner.levels import LevelDefinition


def level(rows, level_id="test"):
    markers = {symbol: [] for symbol in "PCEG"}
    for row, line in enumerate(rows):
        for column, symbol in enumerate(line):
            if symbol in markers:
                markers[symbol].append((row, column))
    terrain = tuple(line.translate(str.maketrans("PCEG", "....")) for line in rows)
    return LevelDefinition(
        level_id, terrain, markers["P"][0], markers["E"][0],
        frozenset(markers["C"]), tuple(markers["G"]),
    )


class GameTests(unittest.TestCase):
    def session(self, *levels):
        self.assertTrue(hasattr(game, "Session"), "Session rules are unimplemented")
        return game.Session(levels)

    def move(self, session, direction, elapsed=0):
        return session.update(elapsed, game.Command[direction])

    def test_player_traversal(self):
        session = self.session(level((
            ".......", "...CE..", "..#H##.", "...H...", "#P.H..#", "#######",
        )))
        for direction, expected in (
            ("LEFT", (4, 1)), ("UP", (4, 1)), ("RIGHT", (4, 2)),
            ("RIGHT", (4, 3)), ("UP", (3, 3)), ("UP", (2, 3)),
            ("UP", (1, 3)), ("DOWN", (2, 3)), ("DOWN", (3, 3)),
            ("DOWN", (4, 3)), ("RIGHT", (4, 4)),
        ):
            self.assertEqual(self.move(session, direction).player, expected)

    def test_unsupported_step_restarts_attempt(self):
        session = self.session(level(("P.C.E", "###..", ".....", "#####")))
        for _ in range(2):
            self.move(session, "RIGHT")
        self.assertEqual(self.move(session, "RIGHT").player, (0, 0))
        self.assertEqual(self.move(session, "LEFT").player, (0, 0))

    def test_fresh_session_starts_on_first_level(self):
        first = level(("PCE", "###"), "first")
        second = level(("CEP", "###"), "second")
        view = self.session(first, second).view()
        self.assertEqual(view.level_id, "first")
        self.assertEqual(view.player, first.player_start)

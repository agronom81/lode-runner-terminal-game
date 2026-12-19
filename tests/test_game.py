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

    def test_chest_collection_and_locked_exit(self):
        session = self.session(level(("PEC.C", "#####")))
        view = self.move(session, "RIGHT")
        self.assertTrue(hasattr(view, "remaining_chests"), "Chest tracking is unimplemented")
        self.assertEqual(view.remaining_chests, 2)
        self.assertFalse(view.exit_open)
        self.assertEqual(self.move(session, "RIGHT").remaining_chests, 1)
        self.move(session, "LEFT")
        self.assertEqual(self.move(session, "RIGHT").remaining_chests, 1)
        self.move(session, "RIGHT")
        self.assertTrue(self.move(session, "RIGHT").exit_open)

    def test_session_advances_through_final_exit(self):
        levels = tuple(level(("PCE", "###"), str(index)) for index in range(3))
        session = self.session(*levels)
        for index in range(3):
            self.move(session, "RIGHT")
            view = self.move(session, "RIGHT")
            if index < 2:
                self.assertEqual(view.level_id, str(index + 1))
                self.assertEqual(view.player, (0, 0))
                self.assertEqual(view.remaining_chests, 1)
                self.assertFalse(view.complete)
        self.assertTrue(view.complete)
        self.assertEqual(self.move(session, "LEFT", 30), view)
        self.assertEqual(self.session(*levels).view().level_id, "0")

    def test_idle_guard_pursuit_across_heights(self):
        session = self.session(level((
            ".....", "..HPC", ".#H##", "..H..", "G.H.E", "#####",
        )))
        view = session.update(1.6)
        self.assertTrue(hasattr(view, "guards"), "Guard pursuit is unimplemented")
        self.assertEqual(view.guards, ((2, 2),))
        self.assertEqual(view.player, (1, 3))
        self.assertEqual(session.update(0.4).guards, ((1, 2),))

    def test_player_can_widen_gap(self):
        session = self.session(level(("G..P......CE", "############")))
        for _ in range(4):
            view = self.move(session, "RIGHT", 0.1)
        self.assertEqual(view.player, (0, 7))
        self.assertEqual(view.guards, ((0, 1),))
        blocked = self.session(level(("G.PCE", "#.###")))
        self.assertEqual(blocked.update(2).guards, ((0, 0),))

    def test_guard_deadlines_in_order(self):
        session = self.session(level(("GG.....PCE", "##########")))
        self.assertEqual(session.update(0.399).guards, ((0, 0), (0, 1)))
        self.assertEqual(session.update(0.001).guards, ((0, 0), (0, 2)))
        # The lead guard blocks the rear guard's only route down this corridor.
        self.assertEqual(session.update(0.8).guards, ((0, 0), (0, 4)))

        # The older deadline catches the player before the pending command.
        session = self.session(level(("GP.CE", "#####")))
        view = self.move(session, "RIGHT", 0.9)
        self.assertEqual(view.player, (0, 1))
        self.assertEqual(view.guards, ((0, 0),))
        self.assertEqual(session.update(0.39).guards, ((0, 0),))

    def test_catch_at_exit_restarts_current_level(self):
        session = self.session(
            level(("PCE", "###"), "first"), level(("PCEG", "####"), "second"),
        )
        self.move(session, "RIGHT")
        self.move(session, "RIGHT")
        self.move(session, "RIGHT")
        view = self.move(session, "RIGHT", 0.4)
        self.assertFalse(view.complete)
        self.assertEqual(view.level_id, "second")
        self.assertEqual(view.player, (0, 0))
        self.assertEqual(view.remaining_chests, 1)

    def burn(self, session, side, elapsed=0):
        self.assertIn("BURN_" + side, game.Command.__members__, "Burn commands are unimplemented")
        return self.move(session, "BURN_" + side, elapsed)

    def test_burn_targets(self):
        session = self.session(level(("C.P..E", "######")))
        self.assertEqual(self.burn(session, "LEFT").holes, frozenset({(1, 1)}))
        self.assertEqual(self.burn(session, "RIGHT").holes, frozenset({(1, 1), (1, 3)}))
        self.assertEqual(self.burn(session, "RIGHT").holes, frozenset({(1, 1), (1, 3)}))
        for line, floor, side in (
            ("P.CE", "####", "LEFT"), ("PC.E", "####", "RIGHT"),
            ("PHCE", "####", "RIGHT"), ("PGCE", "####", "RIGHT"),
            ("P.EC", "#.##", "RIGHT"), ("PE.C", "####", "RIGHT"),
            ("P#CE", "####", "RIGHT"),
        ):
            with self.subTest(line=line, floor=floor):
                self.assertFalse(self.burn(self.session(level((line, floor))), side).holes)
        session = self.session(level(("PC.E", "####")))
        self.move(session, "RIGHT")
        self.move(session, "RIGHT")
        self.assertEqual(self.burn(session, "LEFT").holes, frozenset({(1, 1)}))

    def test_hole_route_preference_and_trap(self):
        detour = self.session(level((
            "......", ".H..H.", ".H##H.", ".G.PHC", "######", "E.....",
        )))
        self.burn(detour, "LEFT")
        self.assertEqual(detour.update(0.4).guards, ((2, 1),))

        session = self.session(level(("G..P.CE", "#######")))
        self.burn(session, "LEFT")
        view = session.update(0.8)
        self.assertEqual(view.trapped_guards, frozenset({(1, 2)}))
        self.assertEqual(self.move(session, "LEFT", 0.1).player, (0, 2))
        self.assertEqual(self.move(session, "LEFT", 0.1).player, (0, 1))
        self.assertEqual(self.move(session, "RIGHT", 0.1).player, (0, 2))
        self.assertEqual(self.move(session, "RIGHT", 0.1).player, (0, 3))

    def test_empty_hole_closes(self):
        session = self.session(level(("P.CE", "####")))
        self.burn(session, "RIGHT")
        self.assertEqual(session.update(2.999).holes, frozenset({(1, 1)}))
        self.assertFalse(session.update(0.001).holes)

    def test_guard_escape(self):
        session = self.session(level(("G..P.CE", "#######")))
        self.burn(session, "LEFT")
        self.assertTrue(session.update(2.799).trapped_guards)
        view = session.update(0.001)
        self.assertFalse(view.trapped_guards)
        self.assertEqual(view.guards, ((0, 2),))
        self.assertTrue(session.update(0.199).holes)
        self.assertFalse(session.update(0.001).holes)
        self.assertEqual(session.update(0.2).guards, ((0, 0),))

    def test_retry_discards_traps_and_timers(self):
        session = self.session(level(("G..P.CE", "#######")))
        self.burn(session, "LEFT")
        session.update(0.8)
        self.move(session, "RIGHT")
        self.move(session, "RIGHT")
        for _ in range(3):
            self.move(session, "LEFT")
        view = self.move(session, "RIGHT", 2)
        self.assertEqual(view.player, (0, 3))
        self.assertFalse(view.holes)
        self.assertFalse(view.trapped_guards)
        self.assertEqual(view.remaining_chests, 1)
        self.assertEqual(session.update(0.399).guards, ((0, 0),))

    def test_guard_retries_escape_when_another_guard_blocks_it(self):
        session = self.session(level(("G..P.CEG", "########")))
        self.burn(session, "LEFT")
        self.move(session, "LEFT")
        session.update(0.8)
        # Exercise the escape collision with a second guard on the rim.
        self.move(session, "RIGHT")
        blocker = session._attempt.guards[1]
        blocker.position = (0, 2)
        blocker.due = 4 * game.NANOSECONDS
        view = session.update(2)
        self.assertEqual(view.trapped_guards, frozenset({(1, 2)}))
        blocker.position = (0, 7)
        self.assertTrue(session.update(0.399).trapped_guards)
        self.assertFalse(session.update(0.001).trapped_guards)

from random import Random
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


STEP = game.PLAYER_INTERVAL / game.NANOSECONDS
GUARD_STEP = game.GUARD_INTERVAL / game.NANOSECONDS


class GameTests(unittest.TestCase):
    def session(self, *levels):
        self.assertTrue(hasattr(game, "Session"), "Session rules are unimplemented")
        return game.Session(levels, rng=Random(11))

    def move(self, session, direction, elapsed=STEP):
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

    def test_false_brick_drops_player_to_lower_platform(self):
        session = self.session(level(("P.C.E", "###F#", ".....", "XXXXX")))
        for _ in range(3):
            view = self.move(session, "RIGHT")
        self.assertEqual(view.player, (1, 3))
        self.assertEqual(session.update(STEP).player, (2, 3))

    def test_falling_out_of_the_map_restarts_attempt(self):
        session = self.session(level(("P.C.E", "###.#")))
        for _ in range(3):
            self.move(session, "RIGHT")
        self.assertEqual(session.update(STEP).player, (0, 0))

    def test_player_and_guard_can_cross_rope_over_gap(self):
        session = self.session(level(("G.P---...CE", "###...#####")))
        for _ in range(5):
            view = self.move(session, "RIGHT")
        self.assertEqual(view.guards, ((0, 2),))
        self.assertEqual(self.move(session, "RIGHT").guards, ((0, 3),))
        for _ in range(2):
            view = self.move(session, "RIGHT")
        self.assertTrue(view.complete)

    def test_exit_ladder_is_revealed_after_collection(self):
        session = self.session(level(("....E.", "....L.", ".PC.L.", "XXXXXX")))
        self.assertFalse(session.view().exit_visible)
        self.assertEqual(session.view().terrain[1], "......")
        view = self.move(session, "RIGHT")
        self.assertTrue(view.exit_visible)
        self.assertEqual(view.terrain[1], "....H.")
        for direction in ("RIGHT", "RIGHT", "UP", "UP"):
            view = self.move(session, direction)
        self.assertTrue(view.complete)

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
        self.assertEqual(session.update(4 * GUARD_STEP).guards, ((2, 2),))
        self.assertEqual(session.update(GUARD_STEP).guards, ((1, 2),))

    def test_player_moves_twice_per_guard_step(self):
        session = self.session(level(("G..P......CE", "############")))
        for _ in range(4):
            view = self.move(session, "RIGHT")
        self.assertEqual(view.player, (0, 7))
        self.assertEqual(view.guards, ((0, 2),))

    def test_player_commands_are_queued_until_the_next_step(self):
        session = self.session(level(("P...CE", "######")))
        self.assertEqual(self.move(session, "RIGHT", 0).player, (0, 1))
        self.assertEqual(self.move(session, "RIGHT", 0).player, (0, 1))
        self.assertEqual(session.update(STEP).player, (0, 2))

    def test_guard_updates_are_staggered_and_cells_are_exclusive(self):
        session = self.session(level(("GG.....PCE", "##########")))
        self.assertEqual(session.update(GUARD_STEP).guards, ((0, 0), (0, 1)))
        self.assertEqual(session.update(STEP).guards, ((0, 0), (0, 2)))
        self.assertEqual(session.update(STEP).guards, ((0, 1), (0, 2)))

    def test_guard_can_catch_player_before_late_command(self):
        session = self.session(level(("GP.CE", "#####")))
        view = self.move(session, "RIGHT", 0.9)
        self.assertEqual(view.player, (0, 1))
        self.assertEqual(view.guards, ((0, 0),))

    def test_guard_pursues_horizontal_player_before_taking_ladder(self):
        session = self.session(level((
            "........", ".G.H.PCE", ".##H####", "...H....", "########",
        )))
        view = session.update(2 * GUARD_STEP)
        self.assertEqual(view.guards, ((1, 3),))
        self.assertEqual(session.update(GUARD_STEP).guards, ((1, 4),))

    def test_guard_chooses_shallowest_route_to_the_players_height(self):
        session = self.session(level((
            ".............", "..H.....H.PCE", "##H#####H####",
            "..H.....H....", "..H.G...H....", "#############",
        )))
        self.assertEqual(session.update(GUARD_STEP).guards, ((4, 3),))
        self.assertEqual(session.update(4 * GUARD_STEP).guards, ((1, 2),))

    def test_guard_prefers_exit_above_player_over_exit_below(self):
        session = self.session(level((
            "..H..........", "##H##........", "..H........PC", "..H.G...H..##",
            "..H####.H....", "..H.....H..E.", "#############",
        )))
        self.assertEqual(session.update(GUARD_STEP).guards, ((3, 3),))
        self.assertEqual(session.update(4 * GUARD_STEP).guards, ((0, 2),))

    def test_guard_falls_through_false_brick_to_reach_players_floor(self):
        session = self.session(level(("G.......", "###F####", ".....PCE", "XXXXXXXX")))
        self.assertEqual(session.update(3 * GUARD_STEP + STEP).guards, ((1, 3),))
        self.assertEqual(session.update(STEP).guards[0][0], 2)

    def burn(self, session, side, elapsed=STEP):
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

    def test_concrete_cannot_be_burned(self):
        session = self.session(level(("P.CE", "#X##")))
        self.assertFalse(self.burn(session, "RIGHT").holes)

    def test_hole_closes_after_warning(self):
        session = self.session(level(("P.CE", "####")))
        self.burn(session, "RIGHT", 0)
        self.assertFalse(session.update(3.249).closing_holes)
        self.assertEqual(session.update(0.001).closing_holes, {(1, 1)})
        self.assertEqual(session.update(1.249).holes, {(1, 1)})
        self.assertFalse(session.update(0.001).holes)

    def test_guard_warns_and_climbs_out_toward_player(self):
        session = self.session(level(("G..P.CE", "#######")))
        self.burn(session, "LEFT", 0)
        self.assertEqual(session.update(2 * GUARD_STEP).trapped_guards, {(1, 2)})
        self.move(session, "RIGHT")
        self.assertFalse(session.update(2.749 - STEP).escaping_guards)
        self.assertEqual(session.update(.001).escaping_guards, {(1, 2)})
        view = session.update(.65)
        self.assertFalse(view.trapped_guards)
        self.assertEqual(view.guards, ((0, 3),))
        self.assertTrue(view.holes)

    def test_standing_on_trapped_guard_delays_escape_until_closure(self):
        session = self.session(level(("G..P..CE", "########")))
        self.burn(session, "LEFT", 0)
        session.update(2 * GUARD_STEP)
        self.assertEqual(self.move(session, "LEFT").player, (0, 2))
        view = session.update(3.35)
        self.assertEqual(view.escaping_guards, {(1, 2)})
        view = session.update(.35)
        self.assertFalse(view.holes)
        self.assertFalse(view.trapped_guards)
        self.assertEqual(view.player, (0, 2))
        self.assertEqual(view.guards[0][0], 0)
        self.assertNotEqual(view.guards[0], view.player)

    def test_guard_respawns_in_air_when_the_top_rows_have_no_platform(self):
        session = self.session(level(("........",) * 3 + ("G..P..CE", "########")))
        self.burn(session, "LEFT", 0)
        session.update(2 * GUARD_STEP)
        self.move(session, "LEFT")
        view = session.update(4.5 - 2 * GUARD_STEP - STEP)
        self.assertIn(view.guards[0][0], (0, 1))
        self.assertEqual(session.update(3 * STEP).guards[0][0], 3)

    def test_guard_gold_stays_outstanding_while_carried_then_drops_from_trap(self):
        session = self.session(level(("GC.P..E", "#######")))
        self.burn(session, "LEFT", 0)
        view = session.update(GUARD_STEP)
        self.assertFalse(view.chests)
        self.assertEqual(view.remaining_chests, 1)
        self.assertFalse(view.exit_open)
        view = session.update(GUARD_STEP)
        self.assertEqual(view.trapped_guards, {(1, 2)})
        self.assertEqual(view.chests, {(0, 2)})
        view = self.move(session, "LEFT")
        self.assertEqual(view.remaining_chests, 0)
        self.assertTrue(view.exit_open)

    def test_guard_drops_carried_gold_on_concrete_after_moving(self):
        session = self.session(level(("GC...................PE", "XXXXXXXXXXXXXXXXXXXXXXX")))
        view = session.update(17 * GUARD_STEP)
        self.assertEqual(view.remaining_chests, 1)
        self.assertEqual(len(view.chests), 1)
        self.assertNotIn((0, 1), view.chests)

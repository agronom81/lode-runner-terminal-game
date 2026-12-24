import unittest

from terminal_runner.levels import LEVEL_FILES, LevelLoadError, load_levels


class BundledLevelTests(unittest.TestCase):
    def test_bundled_levels_preflight_in_order(self):
        try:
            bundle = load_levels()
        except LevelLoadError as error:
            self.fail(str(error))
        self.assertEqual(len(bundle), 153)
        self.assertEqual(tuple(level.id + ".txt" for level in bundle), LEVEL_FILES)
        self.assertEqual(len({level.terrain for level in bundle}), len(bundle))
        self.assertFalse(bundle[0].guard_starts)
        self.assertTrue(bundle[1].guard_starts)
        self.assertTrue(bundle[2].guard_starts)
        self.assertEqual(
            tuple(level.id for level in bundle[3:]),
            tuple(f"expedition-{number:03}" for number in range(1, 151)),
        )
        for level in bundle:
            with self.subTest(level=level.id):
                self.assertLessEqual(len(level.terrain) + 2, 24)
                self.assertLessEqual(len(level.terrain[0]), 79)

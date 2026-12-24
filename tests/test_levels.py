from dataclasses import FrozenInstanceError
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from terminal_runner import levels


class LevelTests(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.directory = Path(directory.name)
        self.names = ("terraces.txt", "longwalk.txt", "switchback.txt")
        filenames = patch.object(levels, "LEVEL_FILES", self.names)
        filenames.start()
        self.addCleanup(filenames.stop)
        for name in reversed(self.names):
            (self.directory / name).write_text("P.CEG\n#####\n", encoding="utf-8")

    def test_preflights_ordered_bundle(self):
        self.assertTrue(hasattr(levels, "load_levels"), "Level preflight is unimplemented")
        bundle = levels.load_levels(self.directory)
        self.assertEqual(tuple(level.id for level in bundle), tuple(Path(name).stem for name in self.names))
        self.assertEqual(bundle[0].terrain, (".....", "#####"))
        self.assertEqual(bundle[0].player_start, (0, 0))
        self.assertEqual(bundle[0].exit, (0, 3))
        self.assertEqual(bundle[0].chests, frozenset({(0, 2)}))
        self.assertEqual(bundle[0].guard_starts, ((0, 4),))
        with self.assertRaises(FrozenInstanceError):
            bundle[0].id = "changed"

    def test_retains_special_tiles_as_terrain(self):
        (self.directory / self.names[0]).write_text("P-CE\nXLHF\n", encoding="utf-8")
        self.assertEqual(levels.load_levels(self.directory)[0].terrain, (".-..", "XLHF"))

    def test_identifies_invalid_level(self):
        self.assertTrue(hasattr(levels, "LevelLoadError"), "Level validation is unimplemented")
        path = self.directory / self.names[-1]
        for raw in (b"", b"PCE\n##", b"PCE?", b"PCE ", b"PCE\x0b###", b"PPCE", b"PCEE", b"PCC", b"CCE", b"PE", b"\xff"):
            with self.subTest(raw=raw):
                path.write_bytes(raw)
                with self.assertRaisesRegex(levels.LevelLoadError, "switchback"):
                    levels.load_levels(self.directory)
        path.unlink()
        with self.assertRaisesRegex(levels.LevelLoadError, "switchback"):
            levels.load_levels(self.directory)
        path.mkdir()
        with self.assertRaisesRegex(levels.LevelLoadError, "switchback"):
            levels.load_levels(self.directory)

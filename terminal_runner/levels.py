"""Load and validate the ordered bundle of UTF-8 maps."""

from dataclasses import dataclass
from pathlib import Path

Position = tuple[int, int]
LEVEL_FILES = ("terraces.txt", "longwalk.txt", "switchback.txt") + tuple(
    f"expedition-{number:03}.txt" for number in range(1, 151)
)
LEVEL_DIRECTORY = Path(__file__).parent / "assets" / "levels"
SYMBOLS = frozenset(".#XHL-FCEPG")


@dataclass(frozen=True, slots=True)
class LevelDefinition:
    id: str
    terrain: tuple[str, ...]
    player_start: Position
    exit: Position
    chests: frozenset[Position]
    guard_starts: tuple[Position, ...]


class LevelLoadError(ValueError):
    def __init__(self, level_id: str, reason: str):
        self.level_id = level_id
        super().__init__(f"Could not load level {level_id!r}: {reason}")


def load_levels(directory: Path = LEVEL_DIRECTORY) -> tuple[LevelDefinition, ...]:
    return tuple(_load_map(directory / filename) for filename in LEVEL_FILES)


def _load_map(path: Path) -> LevelDefinition:
    level_id = path.stem
    try:
        rows = path.read_text(encoding="utf-8").removesuffix("\n").split("\n")
    except (OSError, UnicodeError) as error:
        raise LevelLoadError(level_id, str(error)) from error

    if not rows[0] or any(len(row) != len(rows[0]) for row in rows):
        raise LevelLoadError(level_id, "expected a nonempty rectangular map")
    if any(set(row) - SYMBOLS for row in rows):
        raise LevelLoadError(level_id, "unknown map symbol")

    markers: dict[str, list[Position]] = {symbol: [] for symbol in "PCEG"}
    for row_index, row in enumerate(rows):
        for column, symbol in enumerate(row):
            if symbol in markers:
                markers[symbol].append((row_index, column))

    if len(markers["P"]) != 1 or len(markers["E"]) != 1 or not markers["C"]:
        raise LevelLoadError(level_id, "expected one player, one exit, and at least one chest")

    terrain = tuple(row.translate(str.maketrans("PCEG", "....")) for row in rows)
    return LevelDefinition(
        level_id, terrain, markers["P"][0], markers["E"][0],
        frozenset(markers["C"]), tuple(markers["G"]),
    )

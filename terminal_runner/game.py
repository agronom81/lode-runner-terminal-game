"""Terminal-independent rules for one in-memory game session."""

from dataclasses import dataclass
from enum import Enum, auto

from .levels import LevelDefinition, Position


class Command(Enum):
    LEFT = auto()
    RIGHT = auto()
    UP = auto()
    DOWN = auto()


STEPS = {
    Command.LEFT: (0, -1),
    Command.RIGHT: (0, 1),
    Command.UP: (-1, 0),
    Command.DOWN: (1, 0),
}


@dataclass(frozen=True, slots=True)
class GameView:
    level_id: str
    player: Position
    terrain: tuple[str, ...]
    chests: frozenset[Position]
    exit: Position
    complete: bool

    @property
    def remaining_chests(self) -> int:
        return len(self.chests)

    @property
    def exit_open(self) -> bool:
        return not self.chests


@dataclass(slots=True)
class _Attempt:
    level: LevelDefinition
    player: Position
    chests: set[Position]

    def cell(self, position: Position) -> str | None:
        row, column = position
        if 0 <= row < len(self.level.terrain) and 0 <= column < len(self.level.terrain[row]):
            return self.level.terrain[row][column]
        return None

    def destination(self, source: Position, direction: Command) -> Position | None:
        row, column = source
        dy, dx = STEPS[direction]
        target = (row + dy, column + dx)
        cell = self.cell(target)
        if cell is None or cell == "#":
            return None
        if dy and "H" not in (self.cell(source), cell):
            return None
        return target

    def supported(self, position: Position) -> bool:
        row, column = position
        return self.cell(position) == "H" or self.cell((row + 1, column)) in ("#", "H")


class Session:
    def __init__(self, levels: tuple[LevelDefinition, ...]):
        if not levels:
            raise ValueError("A session requires at least one level")
        self._levels = tuple(levels)
        self._level_index = 0
        self._complete = False
        self._restart()

    def _restart(self) -> None:
        level = self._levels[self._level_index]
        self._attempt = _Attempt(level, level.player_start, set(level.chests))

    def view(self) -> GameView:
        attempt = self._attempt
        return GameView(
            attempt.level.id, attempt.player, attempt.level.terrain,
            frozenset(attempt.chests), attempt.level.exit, self._complete,
        )

    def _move_player(self, command: Command) -> None:
        attempt = self._attempt
        target = attempt.destination(attempt.player, command)
        if target is None:
            return
        if attempt.supported(target):
            attempt.player = target
            attempt.chests.discard(target)
        elif command in (Command.LEFT, Command.RIGHT):
            self._restart()

    def _finish_if_at_exit(self) -> None:
        attempt = self._attempt
        if attempt.chests or attempt.player != attempt.level.exit:
            return
        if self._level_index + 1 == len(self._levels):
            self._complete = True
        else:
            self._level_index += 1
            self._restart()

    def update(self, elapsed: float, command: Command | None = None) -> GameView:
        if not self._complete and command is not None:
            attempt = self._attempt
            self._move_player(command)
            if self._attempt is attempt:
                self._finish_if_at_exit()
        return self.view()

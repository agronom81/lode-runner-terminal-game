"""Terminal-independent rules for one in-memory game session."""

from collections import deque
from dataclasses import dataclass
from enum import Enum, auto

from .levels import LevelDefinition, Position


NANOSECONDS = 1_000_000_000
GUARD_INTERVAL = 400_000_000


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
    guards: tuple[Position, ...]

    @property
    def remaining_chests(self) -> int:
        return len(self.chests)

    @property
    def exit_open(self) -> bool:
        return not self.chests


@dataclass(slots=True)
class _Guard:
    position: Position
    due: int = GUARD_INTERVAL


@dataclass(slots=True)
class _Attempt:
    level: LevelDefinition
    player: Position
    chests: set[Position]
    guards: list[_Guard]
    time: int = 0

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


    def guard_step(self, guard: _Guard) -> Position | None:
        occupied = {other.position for other in self.guards if other is not guard}
        visited = occupied | {guard.position}
        pending = deque([(guard.position, guard.position)])
        while pending:
            source, first = pending.popleft()
            for direction in STEPS:
                target = self.destination(source, direction)
                if target is None or target in visited or not self.supported(target):
                    continue
                step = target if source == guard.position else first
                if target == self.player:
                    return step
                visited.add(target)
                pending.append((target, step))
        return None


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
        self._attempt = _Attempt(
            level, level.player_start, set(level.chests),
            [_Guard(position) for position in level.guard_starts],
        )

    def view(self) -> GameView:
        attempt = self._attempt
        return GameView(
            attempt.level.id, attempt.player, attempt.level.terrain,
            frozenset(attempt.chests), attempt.level.exit, self._complete,
            tuple(guard.position for guard in attempt.guards),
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

    def _resolve_timestamp(self, when: int, command: Command | None) -> None:
        attempt = self._attempt
        if command is not None:
            self._move_player(command)
            if self._attempt is not attempt:
                return
            if any(guard.position == attempt.player for guard in attempt.guards):
                self._restart()
                return

        for guard in attempt.guards:
            if guard.due != when:
                continue
            guard.due += GUARD_INTERVAL
            step = attempt.guard_step(guard)
            if step is not None:
                guard.position = step
                if step == attempt.player:
                    self._restart()
                    return

        self._finish_if_at_exit()

    def update(self, elapsed: float, command: Command | None = None) -> GameView:
        if self._complete:
            return self.view()

        attempt = self._attempt
        end = attempt.time + max(0, round(elapsed * NANOSECONDS))
        while self._attempt is attempt and not self._complete:
            when = min(end, min((guard.due for guard in attempt.guards), default=end))
            attempt.time = when
            self._resolve_timestamp(when, command if when == end else None)
            if when == end:
                break
        return self.view()

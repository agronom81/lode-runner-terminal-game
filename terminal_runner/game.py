"""Terminal-independent rules for one in-memory game session."""

from collections import Counter, deque
from dataclasses import dataclass, field
from enum import Enum, auto
from random import Random

from .levels import LevelDefinition, Position


NANOSECONDS = 1_000_000_000
PLAYER_INTERVAL = round(NANOSECONDS / 6)
GUARD_INTERVAL = 2 * PLAYER_INTERVAL
HOLE_DURATION = 4_500_000_000
HOLE_WARNING = 1_250_000_000
TRAP_DURATION = 2_750_000_000
ESCAPE_WARNING = 650_000_000
SOLID = frozenset("#X")


class Command(Enum):
    LEFT = auto()
    RIGHT = auto()
    UP = auto()
    DOWN = auto()
    BURN_LEFT = auto()
    BURN_RIGHT = auto()


STEPS = {
    Command.LEFT: (0, -1),
    Command.RIGHT: (0, 1),
    Command.UP: (-1, 0),
    Command.DOWN: (1, 0),
}
HORIZONTAL = (Command.LEFT, Command.RIGHT)
SCAN_ORDER = (Command.DOWN, Command.UP, *HORIZONTAL)


@dataclass(frozen=True, slots=True)
class GameView:
    level_id: str
    player: Position
    terrain: tuple[str, ...]
    chests: frozenset[Position]
    exit: Position
    complete: bool
    guards: tuple[Position, ...]
    holes: frozenset[Position]
    trapped_guards: frozenset[Position]
    remaining_chests: int
    closing_holes: frozenset[Position]
    escaping_guards: frozenset[Position]
    exit_visible: bool

    @property
    def exit_open(self) -> bool:
        return self.remaining_chests == 0


@dataclass(slots=True)
class _Guard:
    position: Position
    due: int
    trapped: bool = False
    carry_steps: int = 0
    gold_origin: Position | None = None


@dataclass(slots=True)
class _Attempt:
    level: LevelDefinition
    player: Position
    chests: Counter[Position]
    guards: list[_Guard]
    has_hidden_ladders: bool
    remaining_chests: int
    time: int = 0
    player_due: int = 0
    gravity_due: int = PLAYER_INTERVAL
    holes: dict[Position, int] = field(default_factory=dict)

    def cell(self, position: Position) -> str | None:
        row, column = position
        if not (0 <= row < len(self.level.terrain) and 0 <= column < len(self.level.terrain[row])):
            return None
        if position in self.holes:
            return "."
        cell = self.level.terrain[row][column]
        if cell == "L":
            return "." if self.remaining_chests else "H"
        return cell

    def below(self, position: Position) -> Position:
        return position[0] + 1, position[1]

    def above(self, position: Position) -> Position:
        return position[0] - 1, position[1]

    def supported(self, position: Position) -> bool:
        return (
            self.cell(position) in ("H", "-")
            or self.cell(self.below(position)) in ("#", "X", "H")
        )

    def destination(self, source: Position, direction: Command) -> Position | None:
        dy, dx = STEPS[direction]
        target = (source[0] + dy, source[1] + dx)
        cell = self.cell(target)
        if cell is None or cell in SOLID or (cell == "F" and direction is not Command.DOWN):
            return None
        if dy and "H" not in (self.cell(source), cell):
            return None
        return target

    def burn(self, offset: int) -> None:
        row, column = self.player
        above = (row, column + offset)
        floor = self.below(above)
        if (
            self.cell(floor) != "#" or self.cell(above) != "."
            or above == self.level.exit or above in self.chests
            or any(guard.position == above for guard in self.guards)
        ):
            return
        self.holes[floor] = self.time + HOLE_DURATION

    def next_deadline(self, end: int, pending: bool) -> int:
        return min(
            end, self.gravity_due,
            max(self.time, self.player_due) if pending else end,
            min((guard.due for guard in self.guards), default=end),
            min(self.holes.values(), default=end),
        )

    def side_exit(self, position: Position) -> bool:
        for direction in HORIZONTAL:
            target = self.destination(position, direction)
            if target is not None and self.supported(target):
                return True
        return False

    def vertical_exits(
        self, source: Position, direction: Command, occupied: set[Position],
    ) -> list[tuple[int, Position, int]]:
        """Find exits along one ladder or drop, with their first step and distance."""
        exits = []
        position = source
        distance = 0
        first = None
        while True:
            falling = direction is Command.DOWN and not self.supported(position)
            target = self.below(position) if falling else self.destination(position, direction)
            if target is None or target in occupied or self.cell(target) is None:
                return exits
            if first is None:
                first = target
            position = target
            distance += 1
            if self.side_exit(position):
                exits.append((position[0], first, distance))

    def guard_step(self, guard: _Guard) -> Position | None:
        source = guard.position
        player_y, player_x = self.player
        occupied = {other.position for other in self.guards if other is not guard}
        if source[0] == player_y and source[1] != player_x:
            direction = Command.LEFT if player_x < source[1] else Command.RIGHT
            position = source
            first = self.destination(source, direction)
            while position != self.player:
                target = self.destination(position, direction)
                if target is None or target in occupied or not self.supported(target):
                    break
                position = target
            if position == self.player:
                return first

        candidates = []
        for direction in SCAN_ORDER:
            if direction in HORIZONTAL:
                position = source
                distance = 0
                first = self.destination(source, direction)
                while True:
                    target = self.destination(position, direction)
                    if target is None or target in occupied:
                        break
                    position = target
                    distance += 1
                    exits = self.vertical_exits(position, Command.DOWN, occupied)
                    if self.supported(position):
                        exits += self.vertical_exits(position, Command.UP, occupied)
                    candidates.extend((y, first, distance + depth) for y, _, depth in exits)
                    if exits or not self.supported(position):
                        break
            else:
                candidates.extend(self.vertical_exits(source, direction, occupied))
        if candidates:
            def rank(candidate: tuple[int, Position, int]) -> tuple[int, int, int]:
                y, _, distance = candidate
                return (0 if y == player_y else 1 if y < player_y else 2,
                        abs(y - player_y), distance if y == player_y else 0)

            return min(candidates, key=rank)[1]
        # Approach a guard blocking the corridor, or enter a dug passage
        # when the floor scan found no route around it.
        if source[0] == player_y and source[1] != player_x:
            direction = Command.LEFT if player_x < source[1] else Command.RIGHT
            position = source
            while True:
                target = self.destination(position, direction)
                if target in occupied and position != source:
                    return self.destination(source, direction)
                if target is None or target in occupied:
                    break
                if not self.supported(target):
                    if self.below(target) in self.holes:
                        return self.destination(source, direction)
                    break
                position = target
        return None


class Session:
    def __init__(self, levels: tuple[LevelDefinition, ...], *, rng: Random | None = None):
        if not levels:
            raise ValueError("A session requires at least one level")
        self._levels = tuple(levels)
        self._rng = rng if rng is not None else Random()
        self._level_index = 0
        self._complete = False
        # Keep short taps between ticks without accumulating a backlog from key repeat.
        self._commands: deque[Command] = deque(maxlen=2)
        self._restart()

    def _restart(self) -> None:
        level = self._levels[self._level_index]
        count = len(level.guard_starts)
        self._commands.clear()
        self._attempt = _Attempt(
            level, level.player_start, Counter(level.chests),
            [_Guard(position, GUARD_INTERVAL + index * GUARD_INTERVAL // count)
             for index, position in enumerate(level.guard_starts)],
            any("L" in row for row in level.terrain), len(level.chests),
        )

    def view(self) -> GameView:
        attempt = self._attempt
        terrain = tuple(row.replace("L", "." if attempt.remaining_chests else "H")
                        for row in attempt.level.terrain)
        return GameView(
            attempt.level.id, attempt.player, terrain,
            frozenset(attempt.chests), attempt.level.exit, self._complete,
            tuple(guard.position for guard in attempt.guards if guard.position[0] >= 0),
            frozenset(attempt.holes),
            frozenset(guard.position for guard in attempt.guards if guard.trapped),
            attempt.remaining_chests,
            frozenset(position for position, due in attempt.holes.items()
                      if due - attempt.time <= HOLE_WARNING),
            frozenset(guard.position for guard in attempt.guards
                      if guard.trapped and guard.due - attempt.time <= ESCAPE_WARNING),
            not attempt.has_hidden_ladders or not attempt.remaining_chests,
        )

    def _collect(self) -> None:
        attempt = self._attempt
        attempt.remaining_chests -= attempt.chests.pop(attempt.player, 0)

    def _touches_guard(self) -> bool:
        attempt = self._attempt
        return any(not guard.trapped and guard.position == attempt.player for guard in attempt.guards)

    def _move_player(self, command: Command) -> None:
        attempt = self._attempt
        if command is Command.DOWN and attempt.cell(attempt.player) == "-":
            below = attempt.below(attempt.player)
            target = below if attempt.cell(below) not in SOLID and attempt.cell(below) is not None else None
        elif attempt.supported(attempt.player) or self._standing_on_guard():
            target = attempt.destination(attempt.player, command)
        else:
            return
        if target is not None:
            attempt.player = target
            self._collect()

    def _standing_on_guard(self) -> bool:
        attempt = self._attempt
        return any(guard.trapped and guard.position == attempt.below(attempt.player)
                   for guard in attempt.guards)

    def _finish_if_at_exit(self) -> None:
        attempt = self._attempt
        if attempt.remaining_chests or attempt.player != attempt.level.exit:
            return
        if self._level_index + 1 == len(self._levels):
            self._complete = True
        else:
            self._level_index += 1
            self._restart()

    def _resolve_timestamp(self, when: int) -> None:
        attempt = self._attempt
        for position, due in tuple(attempt.holes.items()):
            if due != when:
                continue
            del attempt.holes[position]
            if attempt.player == position:
                self._restart()
                return
            for guard in attempt.guards:
                if guard.position == position:
                    self._respawn(guard)

        for guard in attempt.guards:
            if guard.trapped and guard.due == when:
                self._escape(guard)

        if self._commands and attempt.player_due <= when:
            command = self._commands.popleft()
            attempt.player_due = when + PLAYER_INTERVAL
            if command in STEPS:
                self._move_player(command)
            else:
                attempt.burn(-1 if command is Command.BURN_LEFT else 1)

        if attempt.gravity_due == when:
            attempt.gravity_due += PLAYER_INTERVAL
            if not attempt.supported(attempt.player) and not self._standing_on_guard():
                target = attempt.below(attempt.player)
                if attempt.cell(target) is None:
                    self._restart()
                    return
                attempt.player = target
                self._collect()
            for guard in attempt.guards:
                if not guard.trapped and (
                    guard.position[0] < 0 or not attempt.supported(guard.position)
                ):
                    self._fall_guard(guard)

        if self._touches_guard():
            self._restart()
            return
        for guard in attempt.guards:
            if not guard.trapped and guard.due == when:
                self._pursue(guard)
                if self._touches_guard():
                    self._restart()
                    return
        self._finish_if_at_exit()

    def _escape(self, guard: _Guard) -> None:
        attempt = self._attempt
        target = attempt.above(guard.position)
        if target == attempt.player or any(other.position == target for other in attempt.guards):
            guard.due = attempt.time + PLAYER_INTERVAL
            return
        toward_player = Command.LEFT if attempt.player[1] < target[1] else Command.RIGHT
        away = Command.RIGHT if toward_player is Command.LEFT else Command.LEFT
        for direction in (toward_player, away):
            landing = attempt.destination(target, direction)
            if landing is None or not attempt.supported(landing):
                continue
            if any(other.position == landing for other in attempt.guards if other is not guard):
                continue
            guard.position = landing
            guard.trapped = False
            guard.due = attempt.time + GUARD_INTERVAL
            self._guard_gold(guard)
            return
        guard.due = attempt.time + PLAYER_INTERVAL

    def _respawn(self, guard: _Guard) -> None:
        attempt = self._attempt
        if guard.carry_steps:
            self._drop_gold(guard, guard.gold_origin)
        occupied = {other.position for other in attempt.guards if other is not guard}
        occupied.update((attempt.player, attempt.level.exit))
        occupied.update(attempt.chests)
        air = []
        ground = []
        for y, row in enumerate(attempt.level.terrain):
            for x in range(len(row)):
                position = (y, x)
                if position in occupied or attempt.cell(position) in ("#", "X", "F") or position in attempt.holes:
                    continue
                if attempt.supported(position):
                    ground.append(position)
                if y <= 1:
                    landing = position
                    while attempt.cell(landing) is not None and not attempt.supported(landing):
                        landing = attempt.below(landing)
                    if attempt.cell(landing) is not None:
                        air.append(position)
        if air or ground:
            guard.position = self._rng.choice(air or ground)
        else:
            # A crowded level can be temporarily out of cells. Retry on the next gravity tick.
            guard.position = (-1, guard.position[1])
        guard.due = attempt.time + GUARD_INTERVAL
        guard.trapped = False

    def _drop_gold(self, guard: _Guard, position: Position | None) -> None:
        attempt = self._attempt
        assert position is not None
        guard.carry_steps = 0
        guard.gold_origin = None
        if attempt.player == position:
            attempt.remaining_chests -= 1
        else:
            attempt.chests[position] += 1

    def _guard_gold(self, guard: _Guard) -> None:
        attempt = self._attempt
        position = guard.position
        if guard.carry_steps:
            guard.carry_steps = max(1, guard.carry_steps - 1)
            if (
                guard.carry_steps == 1 and attempt.cell(position) == "."
                and attempt.cell(attempt.below(position)) in SOLID
                and position not in attempt.chests and position != attempt.level.exit
            ):
                self._drop_gold(guard, position)
        elif attempt.chests[position]:
            attempt.chests[position] -= 1
            if not attempt.chests[position]:
                del attempt.chests[position]
            guard.carry_steps = self._rng.randint(5, 15) + 1
            guard.gold_origin = position

    def _fall_guard(self, guard: _Guard) -> None:
        attempt = self._attempt
        if guard.position[0] < 0:
            self._respawn(guard)
            return
        target = attempt.below(guard.position)
        if attempt.cell(target) is None:
            self._respawn(guard)
            return
        if any(other.position == target for other in attempt.guards if other is not guard):
            return
        guard.position = target
        if target in attempt.holes:
            if guard.carry_steps:
                self._drop_gold(guard, attempt.above(target))
            guard.trapped = True
            guard.due = attempt.time + TRAP_DURATION + ESCAPE_WARNING
        else:
            self._guard_gold(guard)

    def _pursue(self, guard: _Guard) -> None:
        attempt = self._attempt
        guard.due += GUARD_INTERVAL
        if not attempt.supported(guard.position):
            return
        step = attempt.guard_step(guard)
        if step is not None:
            guard.position = step
            self._guard_gold(guard)
            if attempt.below(step) in attempt.holes and not attempt.supported(step):
                self._fall_guard(guard)

    def update(self, elapsed: float, command: Command | None = None) -> GameView:
        if self._complete:
            return self.view()

        attempt = self._attempt
        end = attempt.time + max(0, round(elapsed * NANOSECONDS))
        while self._attempt is attempt and not self._complete:
            when = attempt.next_deadline(end, bool(self._commands))
            attempt.time = when
            if when == end and command is not None:
                self._commands.append(command)
            self._resolve_timestamp(when)
            if when == end:
                break
        return self.view()

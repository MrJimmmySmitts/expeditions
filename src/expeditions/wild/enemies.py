"""How the enemies move: a way of walking for each, on AlloEngine's Behaviour (no toolkit).

A :class:`Walk` only chooses; the game (:mod:`expeditions.wild.march`) then moves the enemy, or
lets it bite the party or take food. All of it draws on the game's seeded randomness, so a game
replays exactly. Which enemy walks which way is :class:`~expeditions.wild.things.Kind`'s to say.

An enemy that has just bitten (:attr:`Walk.rest` above 0) keeps off the party until it can bite
again, and so do those a trinket calms (:attr:`Walk.calmed`) while the party has had one.
"""

from __future__ import annotations

import random
from abc import abstractmethod
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from typing import ClassVar

from arcadekit.behaviours import Behaviour
from arcadekit.paths import Cell

Step = tuple[int, int]
"""A way to go: one cell across or down."""
WAYS: tuple[Step, ...] = ((1, 0), (0, 1), (-1, 0), (0, -1))


@dataclass(frozen=True)
class Sight:
    """What enemies know: the party's cells, its tail, the food, and how near to chase.

    ``calm``: the party has had a trinket, so the enemies it calms keep off it.
    """

    body: frozenset[Cell]
    tail: Cell
    food: tuple[Cell, ...]
    notice: int
    blocked: Callable[[Cell], bool]
    """Whether an enemy can't move into a cell: something's there."""
    rng: random.Random
    calm: bool = False


def ahead(cell: Cell, way: Step) -> Cell:
    """Return the cell one step from ``cell`` along ``way``."""
    return cell[0] + way[0], cell[1] + way[1]


def distance(a: Cell, b: Cell) -> int:
    """Return how many cells apart ``a`` and ``b`` are, across plus down."""
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


@dataclass
class Walk(Behaviour[Cell, Sight]):
    """One enemy's way of walking, a cell at a time, and how it's getting on."""

    calmed: ClassVar[bool] = False
    """Whether a trinket keeps it off the party."""
    takes_food: ClassVar[bool] = False
    """Whether it takes the food it moves onto."""

    way: Step = (1, 0)  # the way it's going
    rest: int = 0  # steps until it can bite again
    since_move: int = 0

    @abstractmethod
    def choose(self, here: Cell, sight: Sight) -> Step | None:
        """Return the way to go from ``here`` (``None``: nowhere)."""

    def aim(self, here: Cell, world: Sight) -> Cell | None:
        """Return the cell to move into next, turned to face it (``None``: stay put)."""
        way = self.choose(here, world)
        if way is None:
            return None
        self.way = way
        return ahead(here, way)

    def due(self, every: int) -> bool:
        """Count a step; return whether it moves on this one, moving once in ``every``."""
        self.rest = max(self.rest - 1, 0)
        self.since_move += 1
        if self.since_move < every:
            return False
        self.since_move = 0
        return True

    def bit(self, rest: int) -> None:
        """Turn away from the party it's just bitten, and keep off for ``rest`` steps."""
        self.rest = rest
        self.way = self.back

    @property
    def back(self) -> Step:
        """Return the way it came."""
        return -self.way[0], -self.way[1]

    @property
    def right(self) -> Step:
        """Return the way to its right."""
        return -self.way[1], self.way[0]

    # ----- what a walk is made of -----

    def keeps_off(self, sight: Sight) -> bool:
        """Return whether it's leaving the party alone for now."""
        return bool(self.rest) or (sight.calm and self.calmed)

    def free(self, here: Cell, way: Step, sight: Sight) -> bool:
        """Return whether it may go ``way`` from ``here``."""
        cell = ahead(here, way)
        return not sight.blocked(cell) and not (self.keeps_off(sight) and cell in sight.body)

    def first(self, here: Cell, ways: Sequence[Step], sight: Sight) -> Step | None:
        """Return the first of ``ways`` that's free."""
        return next((way for way in ways if self.free(here, way, sight)), None)

    def towards(self, here: Cell, target: Cell, sight: Sight) -> Step | None:
        """Return the free way that closes on ``target``, if there is one."""
        now = distance(here, target)
        closer = [way for way in WAYS if distance(ahead(here, way), target) < now]
        return self.first(here, closer, sight)

    def anywhere(self, here: Cell, sight: Sight) -> Step | None:
        """Return a free way at random, doubling back only when there's nothing else."""
        ways = [way for way in WAYS if way != self.back and self.free(here, way, sight)]
        if not ways and self.free(here, self.back, sight):
            ways = [self.back]
        return sight.rng.choice(ways) if ways else None


class Wander(Walk):
    """Goes anywhere, rarely doubling back."""

    def choose(self, here: Cell, sight: Sight) -> Step | None:
        """Go any way that's free."""
        return self.anywhere(here, sight)


class Plod(Walk):
    """Goes straight on, and turns back at anything in its way."""

    def choose(self, here: Cell, sight: Sight) -> Step | None:
        """Go on, or back."""
        return self.first(here, [self.way, self.back], sight)


class Patrol(Walk):
    """Goes straight on, turning right at anything in its way, and takes the food it finds."""

    takes_food = True

    def choose(self, here: Cell, sight: Sight) -> Step | None:
        """Go on, or right, or left, or back."""
        left = -self.right[0], -self.right[1]
        return self.first(here, [self.way, self.right, left, self.back], sight)


class Forage(Walk):
    """Makes for the nearest food and takes it; with none about, it wanders."""

    calmed = True
    takes_food = True

    def choose(self, here: Cell, sight: Sight) -> Step | None:
        """Go towards the food."""
        if not sight.food:
            return self.anywhere(here, sight)
        nearest = min(sight.food, key=lambda food: distance(food, here))
        return self.towards(here, nearest, sight) or self.anywhere(here, sight)


class Chase(Walk):
    """Chases the back of the party once it's near enough (Stealth keeps it off longer).

    Otherwise, it wanders.
    """

    calmed = True

    def choose(self, here: Cell, sight: Sight) -> Step | None:
        """Go after the party's tail."""
        chasing = not self.keeps_off(sight) and distance(here, sight.tail) <= sight.notice
        after = self.towards(here, sight.tail, sight) if chasing else None
        return after or self.anywhere(here, sight)

"""The cast: the obstacles and enemies in the wilderness (no toolkit).

Each :class:`Kind` says what a thing is: the character that stands for it in a
chunk's map, its health (``None``: it can't be broken), whether the
party can pass through it, how often it moves, the points beating it is
worth, and how it walks (:mod:`expeditions.wild.enemies`). A :class:`Thing` is
one of them on the board, with its health left and, for an enemy, its own walk.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum

from arcadekit.paths import Cell

from expeditions.wild.enemies import Chase, Forage, Patrol, Plod, Walk, Wander

TREASURE_TOUGHNESS = 2  # a Might below this does nothing to a treasure cache
TREASURE_HEALTH = 3
TREASURE_POINTS = 10
NO_TOUGHNESS = 0


class Kind(Enum):
    """What a thing is: (map character, name, health, solid, moves every n steps, points, walk).

    ``health`` is ``None`` for something that can't be broken. ``steps`` is 0 for
    an obstacle, which has no ``walk``; an enemy moves one cell every ``steps`` steps.
    """

    CACHE = ("c", "Supply cache", 2, True, 0, 0)
    BOULDER = ("#", "Boulder", None, True, 0, 0)
    BRAMBLE = (".", "Bramble", 1, True, 0, 2)
    GATE = ("D", "Locked gate", None, True, 0, 0)
    CHEST = ("C", "Chest", None, True, 0, 20)
    VINES = ("~", "Vines", None, False, 0, 0)
    KEY = ("k", "Key", None, False, 0, 0)
    WOLF = ("b", "Wolf pup", 1, True, 45, 1, Wander)
    BEETLE = ("e", "Giant beetle", 3, True, 30, 3, Plod)
    CROW = ("m", "Crow", 1, True, 24, 1, Forage)
    GOBLIN = ("r", "Goblin thief", 2, True, 36, 2, Chase)
    TROLL = ("V", "Troll", 10, True, 42, 10, Patrol)

    def __init__(  # noqa: PLR0917 - an Enum member's value arrives as positional arguments
        self,
        char: str,
        label: str,
        health: int | None,
        solid: bool,
        steps: int,
        points: int,
        walk: type[Walk] | None = None,
    ) -> None:
        """Unpack the member's value into named attributes."""
        self.char = char
        self.label = label
        self.health = health
        self.solid = solid
        self.steps = steps
        self.points = points
        self.walk = walk

    @property
    def locked(self) -> bool:
        """Return whether a key opens it (it can't be broken)."""
        return self is Kind.GATE or self is Kind.CHEST

    @property
    def enemy(self) -> bool:
        """Return whether this kind moves about the board."""
        return self.walk is not None

    @classmethod
    def from_char(cls, char: str) -> Kind | None:
        """Return the kind ``char`` stands for in a map, or ``None``."""
        return next((kind for kind in cls if kind.char == char), None)


@dataclass
class Thing:
    """One obstacle or enemy on the board.

    ``toughness`` is the least Might that harms it (0 for most things; a
    treasure cache's is higher, so it guards an optional reward). ``walk`` is
    how an enemy gets about, its own (an obstacle has none).
    """

    kind: Kind
    cell: Cell
    health: int | None = None
    toughness: int = NO_TOUGHNESS
    treasure: bool = False
    walk: Walk | None = None

    def __post_init__(self) -> None:
        """Start at full health, with its kind's walk, unless given others."""
        if self.health is None:
            self.health = self.kind.health
        if self.walk is None and self.kind.walk is not None:
            self.walk = self.kind.walk()

    @property
    def points(self) -> int:
        """Return the points beating it is worth."""
        return TREASURE_POINTS if self.treasure else self.kind.points

    @property
    def resting(self) -> bool:
        """Return whether it's an enemy that has just bitten, and can't again yet."""
        return self.walk is not None and self.walk.rest > 0

    def harm(self, damage: int) -> bool:
        """Take one bash of ``damage``; return whether it broke.

        A bash below its toughness does nothing; any other does at least 1.
        """
        if self.health is None or damage < self.toughness:
            return False
        self.health -= max(damage, 1)
        return self.health <= 0


def treasure_cache(cell: Cell) -> Thing:
    """Return a treasure cache at ``cell``: tough, and worth beating."""
    return Thing(Kind.CACHE, cell, TREASURE_HEALTH, toughness=TREASURE_TOUGHNESS, treasure=True)

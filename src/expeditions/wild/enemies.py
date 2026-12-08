"""How the enemies move: where each wants to go next (no toolkit).

:func:`next_cell` only chooses; the game (:mod:`expeditions.wild.march`)
then moves the enemy, or lets it bite the party or take food. All of it
draws on the game's seeded randomness, so a game replays exactly.

* A **wolf pup** wanders, rarely doubling back.
* A **giant beetle** walks in a straight line and turns back at anything in its way.
* A **crow** flies to the nearest food.
* A **goblin** chases the back of the party once it's near enough (Stealth keeps it off
  longer); otherwise it wanders.
* The **troll** patrols: straight on, turning right at anything in its way.

An enemy that has just bitten (``rest`` above 0) keeps off the party until it
can bite again, and so do goblins and crows while the party has had a trinket
(:data:`CALMED`).
"""

from __future__ import annotations

import random
from collections.abc import Callable
from dataclasses import dataclass
from typing import Protocol

from expeditions.wild.things import Cell, Kind, Thing

WAYS = ((1, 0), (0, 1), (-1, 0), (0, -1))
Open = Callable[[tuple[int, int]], bool]
"""Whether an enemy may step along a way."""
CALMED = frozenset({Kind.GOBLIN, Kind.CROW})
"""The enemies a trinket keeps off the party."""


class Field(Protocol):
    """What an enemy can see of the board."""

    def blocked(self, cell: Cell) -> bool:
        """Return whether an enemy can't move into ``cell`` (off the board, or taken)."""
        ...  # pragma: no cover - a protocol


@dataclass(frozen=True)
class Sight:
    """What enemies are after: the party's cells, its tail, the food, and how near to chase.

    ``calm``: the party has had a trinket, so :data:`CALMED` enemies keep off it.
    """

    body: frozenset[Cell]
    tail: Cell
    food: tuple[Cell, ...]
    notice: int
    calm: bool = False


def ahead(cell: Cell, way: tuple[int, int]) -> Cell:
    """Return the cell one step from ``cell`` along ``way``."""
    return cell[0] + way[0], cell[1] + way[1]


def distance(a: Cell, b: Cell) -> int:
    """Return how many cells apart ``a`` and ``b`` are, across plus down."""
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def next_cell(thing: Thing, field: Field, sight: Sight, rng: random.Random) -> Cell | None:
    """Return the cell ``thing`` moves into next (turning it), or ``None`` to stay put."""
    kind = thing.kind
    keep_off = bool(thing.rest) or (sight.calm and kind in CALMED)

    def open_(way: tuple[int, int]) -> bool:
        cell = ahead(thing.cell, way)
        return not field.blocked(cell) and not (keep_off and cell in sight.body)

    if kind is Kind.CROW and sight.food:
        target = min(sight.food, key=lambda food: distance(food, thing.cell))
        return _towards(thing, target, open_) or _wander(thing, open_, rng)
    if kind is Kind.GOBLIN and not keep_off and distance(thing.cell, sight.tail) <= sight.notice:
        return _towards(thing, sight.tail, open_) or _wander(thing, open_, rng)
    if kind is Kind.BEETLE:
        return _straight(thing, open_, [(-thing.way[0], -thing.way[1])])
    if kind is Kind.TROLL:
        right = (-thing.way[1], thing.way[0])
        return _straight(
            thing, open_, [right, (-right[0], -right[1]), (-thing.way[0], -thing.way[1])]
        )
    return _wander(thing, open_, rng)


def _go(thing: Thing, way: tuple[int, int]) -> Cell:
    thing.way = way
    return ahead(thing.cell, way)


def _towards(thing: Thing, target: Cell, open_: Open) -> Cell | None:
    """Step along whichever way closes on ``target`` most, if one is open."""
    ways = sorted(WAYS, key=lambda way: distance(ahead(thing.cell, way), target))
    for way in ways:
        if distance(ahead(thing.cell, way), target) < distance(thing.cell, target) and open_(way):
            return _go(thing, way)
    return None


def _straight(thing: Thing, open_: Open, turns: list[tuple[int, int]]) -> Cell | None:
    """Keep going, or take the first open way of ``turns``."""
    for way in [thing.way, *turns]:
        if open_(way):
            return _go(thing, way)
    return None


def _wander(thing: Thing, open_: Open, rng: random.Random) -> Cell | None:
    """Take a random open way, doubling back only when there's nothing else."""
    back = (-thing.way[0], -thing.way[1])
    ways = [way for way in WAYS if way != back and open_(way)]
    if not ways:
        ways = [back] if open_(back) else []
    return _go(thing, rng.choice(ways)) if ways else None

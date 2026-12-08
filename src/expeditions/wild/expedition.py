"""An expedition into the wilderness: no borders, harder further out (no toolkit).

The party and its rules are the marcher's (:mod:`expeditions.wild.march`):
its size is its health, bumps stall it, enemies bite. What the open world adds:

* **No edge.** The world (:mod:`expeditions.wild.world`) goes on in
  every way, chunk after chunk; only boulders and the cast get in the way.
* **Rings.** Reaching a ring further out than any before scores
  :data:`RING_POINTS`, and the party quickens a step, down to
  :data:`FASTEST_PACE`.
* **Food doesn't grow back**: each chunk has its own few rations and other
  pickups (:mod:`expeditions.wild.pickups`), and a cache may drop
  a ration.
* **Only enemies near the leader move** (:data:`~expeditions.wild.world.NEAR`).
* **The view follows the leader** (:mod:`expeditions.wild.view`); the
  chunks near it are made as the leader comes, so what's in view is there to draw.
* A run goes on until the party has no one left, or the leader walks into it.

The score: what's eaten its points, an enemy or obstacle its worth when beaten, and each new
ring's points.
"""

from __future__ import annotations

from expeditions.classic import COLUMNS, ROWS
from expeditions.stats import PartyStats
from expeditions.wild.chunks import Maker, chunk_of, make_chunk, ring_of
from expeditions.wild.march import Marcher
from expeditions.wild.pickups import Food
from expeditions.wild.things import Cell, Thing
from expeditions.wild.view import centred, follow
from expeditions.wild.world import World

START_LENGTH = 6
RING_POINTS = 10
START_PACE = 22  # steps between moves in the camp: about 5.5 cells a second
FASTEST_PACE = 14
TOP = 1
"""The rows above the view, for the ring and the length (the view starts there)."""
BOTTOM = 1
"""The rows under the view, for what the level gives the party."""


class Expedition(Marcher):
    """One run in the open world, played with the party's ``stats`` (from the level)."""

    width = float(COLUMNS)
    height = float(TOP + ROWS + BOTTOM)

    def __init__(
        self, seed: int, stats: PartyStats | None = None, maker: Maker = make_chunk
    ) -> None:
        """Start a run in the camp, waiting for the first arrow key; ``maker`` makes chunks."""
        super().__init__(seed, stats)
        self.world = World(seed, maker)
        self.furthest = 0  # the furthest ring reached
        self.lay_out(self.world.start, START_LENGTH)
        self.view = centred(self.head)  # the view's top left cell
        self.world.around(self.head)

    # ----- what the UI reads -----

    @property
    def ring(self) -> int:
        """Return the ring the leader is in (0: the camp's)."""
        return ring_of(chunk_of(self.head))

    # ----- the world -----

    @property
    def pace(self) -> int:
        """Return the steps between moves: one fewer for each ring reached, to the fastest."""
        return max(START_PACE - self.furthest, FASTEST_PACE)

    @property
    def enemies(self) -> list[Thing]:
        """Return the enemies near the leader: the only ones that move."""
        return self.world.enemies_near(self.head)

    def thing_at(self, cell: Cell) -> Thing | None:
        """Return the thing at ``cell``, or ``None``."""
        return self.world.thing_at(cell)

    def remove(self, thing: Thing) -> None:
        """Take ``thing`` out of the world."""
        self.world.remove(thing)

    def relocate(self, thing: Thing, cell: Cell) -> None:
        """Move an enemy to ``cell``, into another chunk if it crosses."""
        self.world.move(thing, cell)

    def food_at(self, cell: Cell) -> Food | None:
        """Return the food at ``cell``, or ``None``."""
        return self.world.food_at(cell)

    def take_food(self, cell: Cell) -> None:
        """Take the food at ``cell``: it doesn't grow back."""
        self.world.take_food(cell)

    def add_food(self, cell: Cell, food: Food = Food.RATION) -> None:
        """Put ``food`` at ``cell``."""
        self.world.add_food(cell, food)

    def food_in_sight(self) -> tuple[Cell, ...]:
        """Return the food near the leader."""
        return self.world.food_near(self.head)

    def arrived(self, cell: Cell) -> None:
        """Follow with the view, make the chunks near, and score a ring further out than before.

        A new ring quickens the party too.
        """
        self.view = follow(self.view, cell)
        self.world.around(cell)
        ring = ring_of(chunk_of(cell))
        if ring > self.furthest:
            self.score += RING_POINTS * (ring - self.furthest)
            self.furthest = ring

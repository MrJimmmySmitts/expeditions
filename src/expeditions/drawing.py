"""How each mode looks: the engine's plain shapes, until the art comes.

An enemy is told by its letter as well as its colour; everything else has a shape of its own.
"""

from __future__ import annotations

from sketchkit.sketch import Sketch
from trekkit.look import SnakeLook, TrekLook, usual
from trekkit.signs import As, berries, block, creature, lump, pool, reeds
from trekkit.snake import SnakeGame

from expeditions.wild.expedition import ABOVE, BELOW, Expedition
from expeditions.wild.marsh import MARSH
from expeditions.wild.pickups import BERRIES, PICKUPS
from expeditions.wild.things import (
    BEETLE,
    BRAMBLE,
    CACHE,
    CROW,
    GOBLIN,
    LURKER,
    POOL,
    REEDS,
    TREASURE,
    TROLL,
    WOLF,
)

EXPLORE_LOOK = TrekLook(
    {
        CACHE: As(block, "amber"),
        TREASURE: As(block, "purple"),
        BRAMBLE: As(lump, "muted"),
        WOLF: As(creature, "faint", "w"),
        BEETLE: As(creature, "green", "B"),
        CROW: As(creature, "purple", "c"),
        GOBLIN: As(creature, "amber", "g"),
        TROLL: As(creature, "text", "T"),
        LURKER: As(creature, "red", "L"),
        POOL: As(pool, "primary"),
        REEDS: As(reeds, "green"),
        BERRIES: As(berries, "purple"),
    },
    usual(PICKUPS, lambda game: game.stats.summary),
    top=ABOVE,
    bottom=BELOW,
    grounds={MARSH.name: "amber"},
)
"""The wilderness: what the level gives under it, while nothing's been picked up."""
CLASSIC_LOOK = SnakeLook()


def draw(sketch: Sketch, game: SnakeGame | Expedition) -> None:
    """Draw ``game`` in the look of its mode."""
    if isinstance(game, Expedition):
        EXPLORE_LOOK.draw(sketch, game)
    else:
        CLASSIC_LOOK.draw(sketch, game)

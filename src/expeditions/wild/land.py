"""The wilderness: the camp every expedition starts in, and what each ring further out holds."""

from __future__ import annotations

from arcadekit.goals import Amount
from trekkit.land import Land
from trekkit.maps import Legend, padded
from trekkit.recipes import NONE, Cast, Clumps, Recipe, Scatter

from expeditions.wild.landmarks import LANDMARKS, SIZE
from expeditions.wild.marsh import MARSH
from expeditions.wild.pickups import BERRIES, FEAST, PICKUPS, RATION, SHIELD, TONIC, TRINKET
from expeditions.wild.things import (
    BEETLE,
    BOULDER,
    BRAMBLE,
    CACHE,
    CROW,
    GOBLIN,
    KINDS,
    TREASURE,
    TROLL,
    VINES,
    WOLF,
)

CAMP = padded(
    SIZE,
    "",
    "",
    "   c        a",
    "",
    "      a",
    "            .",
    "  a",
    "",
    "       S    a",
    "",
    "   .",
    "        c",
    "  a         a",
)
"""A calm place: a few rations, and no enemies."""

WILDERNESS = Recipe(
    Clumps(BOULDER, Amount(0, 1, most=3, least=0), extra=1),
    (
        Scatter(CACHE, extra=1),
        Scatter(TREASURE, first=2, chance=0.25),
        Scatter(BRAMBLE, NONE, extra=1),
        Scatter(VINES, NONE, extra=1, first=2),
        Scatter(RATION, Amount(3, -1, every=2), extra=1),
        Cast(
            ((WOLF, 1), (CROW, 2), (BEETLE, 2), (GOBLIN, 3)),
            Amount(0, 1, every=3, least=0),
            extra=1,
            most=3,
        ),
        Scatter(TROLL, first=4, chance=0.1),
        Scatter(BERRIES, Amount(0, 1, every=4, most=1, least=0), extra=1),
        Scatter(TONIC, first=2, chance=0.2),
        Scatter(SHIELD, first=2, chance=0.2),
        Scatter(FEAST, first=3, chance=0.15),
        Scatter(TRINKET, first=3, chance=0.2),
    ),
)
"""More enemies, and tougher ones, more boulders and fewer rations each ring further out."""

LAND = Land(SIZE, Legend(KINDS, PICKUPS), CAMP, WILDERNESS, LANDMARKS, countries=(MARSH,))
"""All of it, with patches of marsh further out."""

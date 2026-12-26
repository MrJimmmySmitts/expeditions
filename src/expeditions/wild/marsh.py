"""The marsh: country found in patches further out, of pools, reeds, and what lies low there.

Slower going than the wilderness, with more to eat: about finding a way through, and watching for
bubbles.
"""

from __future__ import annotations

from arcadekit.goals import Amount
from trekkit.land import Country, Landmark
from trekkit.maps import padded
from trekkit.recipes import NONE, Cast, Pools, Recipe, Scatter

from expeditions.wild.landmarks import SIZE
from expeditions.wild.pickups import BERRIES, FEAST, RATION, SHIELD, TONIC, TRINKET
from expeditions.wild.things import BEETLE, CACHE, CROW, LURKER, POOL, REEDS, TREASURE

SHRINE = Landmark(
    "The sunken shrine",
    5,
    padded(
        SIZE,
        "",
        "  k",
        "    =======",
        "   ===   ===",
        "   ==  C  ==",
        "   ==     ==",
        "   ===   ===",
        "    ===D===",
        "      ,,,",
        "   l  ,,,",
        "            l",
        "",
        "  ==      a",
        " ===    =  k",
        "  =     ==",
    ),
)
"""A chest on an island, and one gated way across."""

MARSH = Country(
    "Marsh",
    4,
    Recipe(
        Pools(POOL, Amount(3), extra=2, smallest=5, largest=14),
        (
            Scatter(REEDS, Amount(6), extra=6),
            Scatter(LURKER, extra=1),
            Scatter(CACHE, NONE, extra=1),
            Scatter(TREASURE, chance=0.25),
            Scatter(RATION, extra=1),
            Scatter(BERRIES, extra=2),
            Cast(((CROW, 4), (BEETLE, 4)), NONE, extra=1),
            Scatter(TONIC, chance=0.2),
            Scatter(SHIELD, chance=0.2),
            Scatter(FEAST, chance=0.15),
            Scatter(TRINKET, chance=0.2),
        ),
    ),
    (SHRINE,),
    chance=0.5,
)
"""Pools to go round, reeds that slow the party, and bog lurkers."""

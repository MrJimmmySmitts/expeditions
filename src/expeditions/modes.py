"""The two modes, Explore and Classic, and making a game of either (no toolkit).

Explore is the game: the open wilderness, first, and what's picked until
another is. The classic (Snake, as a party) stays beside it as a separate mode, with its own
best score.
"""

from __future__ import annotations

from expeditions.classic import Snake
from expeditions.party import Party
from expeditions.stats import for_level
from expeditions.wild.expedition import Expedition

EXPLORE = "explore"
CLASSIC = "classic"
MODES = ((EXPLORE, "Explore"), (CLASSIC, "Classic"))
"""(key, name) for each mode, Explore first."""


def make(seed: int, mode: str, party: Party | None = None) -> Snake | Expedition:
    """Return a new game of ``mode`` (Explore for anything but :data:`CLASSIC`).

    ``party`` brings the level, which gives the party its stats in Explore (the
    classic has none), and the outfit it's drawn in, in either.
    """
    party = party or Party()
    game = Snake(seed) if mode == CLASSIC else Expedition(seed, for_level(party.level))
    game.outfit = party.outfit
    return game


def boxes_earned(game: Snake | Expedition) -> int:
    """Return the prize boxes ``game`` has earned so far: one a new ring, one a chest opened.

    The game keeps no prizes on its own; an app that does (such as Number Go Up)
    gives one for each.
    """
    return game.furthest + game.chests if isinstance(game, Expedition) else 0

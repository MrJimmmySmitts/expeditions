"""The two modes, Explore and Classic, and making a game of either.

Explore is the game: the open wilderness, first, and what's picked until another is. Classic, the
snake it grew from, stays beside it with its own best score.
"""

from __future__ import annotations

from trekkit.filing import FileGame
from trekkit.snake import Classic, SnakeGame

from expeditions.party import Party, for_level
from expeditions.wild.expedition import Expedition

EXPLORE = "explore"
CLASSIC = "classic"
MODES = ((EXPLORE, "Explore"), (CLASSIC, "Classic"))
"""(key, name) for each mode, Explore first."""

FIELD = Classic(columns=24, rows=16, length=3, slowest=15, fastest=6, quickens=4)
"""Classic's walled field, and how fast the party goes round it."""


def make(seed: int, mode: str, party: Party | None = None) -> SnakeGame | Expedition:
    """Return a new game of ``mode`` (Explore for anything but :data:`CLASSIC`).

    ``party`` brings the level, which gives the party its stats in Explore (Classic has none), and
    what it wears in either.
    """
    party = party or Party()
    game = SnakeGame(seed, FIELD) if mode == CLASSIC else Expedition(seed, for_level(party.level))
    game.worn = party.worn
    return game


def boxes_earned(game: FileGame) -> int:
    """Return the prize boxes ``game`` has earned so far: one a new ring, one a chest opened.

    The game keeps no prizes on its own; an app that does (such as Number Go Up) gives one for
    each.
    """
    return game.furthest + game.chests if isinstance(game, Expedition) else 0

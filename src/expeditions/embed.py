"""Expeditions inside another app (Number Go Up): everything it takes, in one place (no toolkit).

The game itself, without what it keeps when it stands alone (:mod:`expeditions.progress`) and
without the apps (:mod:`expeditions.desktop`, :mod:`expeditions.phone`): the host app keeps its
own character, save and menus.

- :data:`SPEC`: the game, for arcadeshell's screens.
- :class:`Party` (who goes: the character's level and what's worn), :class:`Worn` (the cosmetics)
  and :func:`for_level` (what a level gives).
- :func:`make` (a game of either mode), :data:`MODES`, :data:`EXPLORE` and :data:`CLASSIC` (the
  modes).
- :class:`Expedition` (the open wilderness) and :class:`SnakeGame` (Classic).
- :func:`boxes_earned`: the prize boxes a game won, for the host to give.

``tests/test_embed.py`` checks that none of this brings in the standalone app.
"""

from __future__ import annotations

from trekkit.snake import SnakeGame
from trekkit.worn import Worn

from expeditions.modes import CLASSIC, EXPLORE, MODES, boxes_earned, make
from expeditions.party import Party, for_level
from expeditions.spec import SPEC
from expeditions.wild.expedition import Expedition

__all__ = [
    "CLASSIC",
    "EXPLORE",
    "MODES",
    "SPEC",
    "Expedition",
    "Party",
    "SnakeGame",
    "Worn",
    "boxes_earned",
    "for_level",
    "make",
]

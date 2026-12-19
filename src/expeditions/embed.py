"""Expeditions inside another app (Number Go Up): everything it takes, in one place (no toolkit).

The game itself, without the standalone app's save, ledger or keeper
(:mod:`expeditions.keeper`) or its windows: the host app keeps its own character, save and
menus, and brings what it gives the party in through :class:`Party`.

- :data:`SPEC`: the game, for arcadeshell's screens.
- :class:`Party` (who goes: the character's level and what they wear),
  :class:`Outfit` (the cosmetics worn) and :data:`PLAIN` (none).
- :func:`make`, :data:`EXPLORE` and :data:`CLASSIC`: making a game of either mode.
- :class:`Expedition` (the open wilderness) and :class:`Snake` (the classic): the games
  :func:`make` makes.
- :func:`boxes_earned`: the prize boxes a game won, for the host to give.
- :func:`for_level`: what a level gives the party.

``tests/test_embed.py`` checks that none of these brings in Qt, Flet or the standalone
app.
"""

from __future__ import annotations

from expeditions.classic import Snake
from expeditions.modes import CLASSIC, EXPLORE, boxes_earned, make
from expeditions.outfit import PLAIN, Outfit
from expeditions.party import Party
from expeditions.spec import SPEC
from expeditions.stats import for_level
from expeditions.wild.expedition import Expedition

__all__ = [
    "CLASSIC",
    "EXPLORE",
    "PLAIN",
    "SPEC",
    "Expedition",
    "Outfit",
    "Party",
    "Snake",
    "boxes_earned",
    "for_level",
    "make",
]

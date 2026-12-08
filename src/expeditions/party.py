"""Who sets out: a :class:`Party`, its level and what it's drawn in (no toolkit).

The level gives the party its stats (:func:`~expeditions.stats.for_level`). On
its own, the game raises it from the expeditions made
(:mod:`expeditions.progress`); an app may bring its own (such as a character's
level) instead, and its own :class:`~expeditions.outfit.Outfit`.
"""

from __future__ import annotations

from dataclasses import dataclass

from expeditions.outfit import PLAIN, Outfit


@dataclass(frozen=True)
class Party:
    """The party's level and what it wears."""

    level: int = 1
    outfit: Outfit = PLAIN

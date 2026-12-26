"""An expedition: :class:`Expedition`, a party's way out into the wilderness."""

from __future__ import annotations

from trekkit.land import Maker
from trekkit.wilds import WildGame, Wilds

from expeditions.party import FRESH, Stats
from expeditions.wild.land import LAND
from expeditions.wild.things import CHEST

ABOVE = BELOW = 1
"""Cells above and below the field, for the words."""
WILDS = Wilds(LAND, length=6, slowest=22, fastest=14, points=10)


class Expedition(WildGame):
    """One expedition, by a party with ``stats``."""

    wilds = WILDS
    width = float(WILDS.window[0])
    height = float(ABOVE + WILDS.window[1] + BELOW)

    def __init__(self, seed: int, stats: Stats = FRESH, maker: Maker | None = None) -> None:
        """Start at the camp; ``maker`` makes the wilderness instead, if it's given."""
        super().__init__(seed, stats.party, maker)
        self.stats = stats

    @property
    def chests(self) -> int:
        """Return how many chests it's opened."""
        return self.beaten[CHEST]

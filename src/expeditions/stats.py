"""The party's stats, which come from its level only (no toolkit).

Level 1 gives a fresh party, which can still go anywhere. Each level
above it raises one stat, in turn (Might, Armour, Reflex, Renown, Stealth, then
Might again), skipping a stat that is already at its most. Nothing is bought,
picked within a run or used up, so the same level always plays the same.
"""

from __future__ import annotations

from dataclasses import dataclass

from arcadekit.core import STEPS_A_SECOND
from arcadekit.growth import raise_in_turn

ORDER = ("might", "armour", "reflex", "renown", "stealth")
"""The stats in the order character levels raise them."""
MOST = {"might": 3, "armour": 2, "reflex": 3, "renown": 1, "stealth": 3}
"""How far each stat can be raised above a fresh party's."""
WINDOW = STEPS_A_SECOND * 3 // 10  # the grace window after a bump: 0.3 s
REFLEX_STEPS = STEPS_A_SECOND // 10  # each point of Reflex adds 0.1 s
NOTICE = 8  # how many cells off a chasing enemy notices the party
NERVE_CELLS = 2  # each point of Stealth makes that 2 cells fewer


@dataclass(frozen=True)
class PartyStats:
    """How many points the party has in each stat, above a fresh party's (all 0)."""

    might: int = 0
    armour: int = 0
    reflex: int = 0
    renown: int = 0
    stealth: int = 0
    level: int = 1  # the level they come from

    @property
    def summary(self) -> str:
        """Return what the level gives the party, in words, for showing under the board."""
        raised = [
            f"{name.capitalize()} +{getattr(self, name)}" for name in ORDER if getattr(self, name)
        ]
        if not raised:
            return f"Level {self.level}: a fresh party"
        return f"Level {self.level}: " + " · ".join(raised)

    @property
    def damage(self) -> int:
        """Return the damage one bash does (before a thing's toughness)."""
        return 1 + self.might

    @property
    def save_chance(self) -> float:
        """Return the chance a bump costs no length (a quarter for each point of Armour)."""
        return self.armour / 4

    @property
    def window(self) -> int:
        """Return the grace window after a bump, in steps."""
        return WINDOW + self.reflex * REFLEX_STEPS

    @property
    def growth(self) -> int:
        """Return the cells a ration adds."""
        return 1 + self.renown

    @property
    def notice(self) -> int:
        """Return how near (in cells, across plus down) a chasing enemy must be to chase."""
        return NOTICE - self.stealth * NERVE_CELLS


def for_level(level: int) -> PartyStats:
    """Return the stats ``level`` gives (level 1 or below: a fresh party)."""
    return PartyStats(**raise_in_turn(level, ORDER, MOST), level=max(level, 1))

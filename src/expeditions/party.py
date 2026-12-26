"""Who sets out: a :class:`Party`, and the :class:`Stats` its level gives it.

Level 1 gives a fresh party, which can still go anywhere. Each level above it raises one stat, in
turn, skipping any already at its most. Nothing is bought, picked within a run or used up, so the
same level always plays the same.

On its own, the game raises the level from the expeditions made (:mod:`expeditions.progress`); an
app may bring its own (such as a character's level) instead, and what's worn.
"""

from __future__ import annotations

from dataclasses import dataclass

from arcadekit.core import steps
from arcadekit.growth import raise_in_turn
from trekkit.trek import Party as Able
from trekkit.worn import PLAIN, Worn

MOST = {"might": 3, "armour": 2, "reflex": 3, "renown": 1, "stealth": 3}
"""How far each stat can be raised above a fresh party's, in the order levels raise them."""


@dataclass(frozen=True)
class Stats:
    """How many points the party has in each stat, above a fresh party's (all 0)."""

    might: int = 0  # damage
    armour: int = 0  # a quarter chance a bump costs no one, for each point
    reflex: int = 0  # a tenth of a second more to turn away in
    renown: int = 0  # more adventurers from a ration
    stealth: int = 0  # goblins notice the party 2 cells later
    level: int = 1  # the level they come from

    @property
    def party(self) -> Able:
        """Return what they come to in the wilderness."""
        return Able(
            damage=1 + self.might,
            spared=self.armour / 4,
            grace=steps(0.3) + self.reflex * steps(0.1),
            more=self.renown,
            notice=8 - 2 * self.stealth,
        )

    @property
    def summary(self) -> str:
        """Return what the level gives, in words."""
        points = {name: getattr(self, name) for name in MOST}
        raised = [f"{name.capitalize()} +{many}" for name, many in points.items() if many]
        return f"Level {self.level}: " + (" · ".join(raised) or "a fresh party")


FRESH = Stats()


def for_level(level: int) -> Stats:
    """Return the stats ``level`` gives (level 1 or below: a fresh party)."""
    return Stats(**raise_in_turn(level, tuple(MOST), MOST), level=max(level, 1))


@dataclass(frozen=True)
class Party:
    """The party's level and what it wears."""

    level: int = 1
    worn: Worn = PLAIN

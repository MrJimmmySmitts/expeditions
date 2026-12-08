"""What the party can eat in the open world, and what each gives (no toolkit).

Rations, berries and feasts only add length and points. The rest
give a short effect, timed (:mod:`expeditions.wild.effects`), never
one for the whole run, so the level stays the only lasting strength:

* a **tonic**: bumps cost no length, and the party's Might is twice as strong;
* a **shield**: the next few bites or bumps cost no length;
* a **trinket**: goblins and crows keep off the party, busy with the shiny thing.

Eating one again starts its time (and a shield's blocks) afresh.
"""

from __future__ import annotations

from enum import Enum

from arcadekit.core import STEPS_A_SECOND


class Food(Enum):
    """A pickup: (map character, name, points, cells it adds, Renown adds more, steps it lasts).

    ``steps`` is 0 for food that only feeds.
    """

    RATION = ("a", "Ration", 1, 1, True, 0)
    BERRIES = ("u", "Berries", 0, 1, False, 0)
    FEAST = ("g", "Feast", 5, 3, True, 0)
    TONIC = ("p", "Battle tonic", 1, 0, False, STEPS_A_SECOND * 8)
    SHIELD = ("o", "Shield", 1, 0, False, STEPS_A_SECOND * 12)
    TRINKET = ("z", "Trinket", 1, 0, False, STEPS_A_SECOND * 10)

    def __init__(  # noqa: PLR0917 - an Enum member's value arrives as positional arguments
        self, char: str, label: str, points: int, cells: int, renown: bool, steps: int
    ) -> None:
        """Unpack the member's value into named attributes."""
        self.char = char
        self.label = label
        self.points = points
        self.cells = cells
        self.renown = renown
        self.steps = steps

    @property
    def timed(self) -> bool:
        """Return whether eating it gives an effect for a while."""
        return self.steps > 0

    def growth(self, renown: int) -> int:
        """Return the cells it adds to a party with ``renown`` points of Renown."""
        return self.cells + (renown if self.renown else 0)

    @classmethod
    def from_char(cls, char: str) -> Food | None:
        """Return the food ``char`` stands for in a map, or ``None``."""
        return next((food for food in cls if food.char == char), None)


SHIELD_BLOCKS = 3
"""The bites or bumps a shield blocks before it's used up."""
TONIC_MIGHT = 2
"""How many times harder the party bites with a tonic."""

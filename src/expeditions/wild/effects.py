"""The timed effects pickups give the party, and how long each has left (no toolkit).

Each effect counts down one step at a time while the game plays; a shield's
also ends once its blocks are used up. What each does is the marcher's
(:mod:`expeditions.wild.march`) and the enemies' to read.
"""

from __future__ import annotations

from arcadekit.core import STEPS_A_SECOND

from expeditions.wild.pickups import SHIELD_BLOCKS, Food


class Effects:
    """The effects on the party now, with the steps each has left."""

    def __init__(self) -> None:
        """Start with none."""
        self.left: dict[Food, int] = {}
        self.blocks = 0  # a shield's bites or bumps still to block

    def start(self, food: Food) -> None:
        """Start ``food``'s effect afresh (nothing, for food that only feeds)."""
        if not food.timed:
            return
        self.left[food] = food.steps
        if food is Food.SHIELD:
            self.blocks = SHIELD_BLOCKS

    def tick(self) -> None:
        """Count every effect down a step, ending those that run out."""
        for food in list(self.left):
            self.left[food] -= 1
            if self.left[food] <= 0:
                self._end(food)

    def on(self, food: Food) -> bool:
        """Return whether ``food``'s effect is on now."""
        return food in self.left

    def block(self) -> bool:
        """Use a shield's block, if one is on; return whether one was."""
        if not self.on(Food.SHIELD):
            return False
        self.blocks -= 1
        if self.blocks <= 0:
            self._end(Food.SHIELD)
        return True

    def shown(self) -> list[tuple[Food, int]]:
        """Return each effect on and the whole seconds it has left (rounded up), in order."""
        return [
            (food, -(-self.left[food] // STEPS_A_SECOND)) for food in Food if food in self.left
        ]

    def _end(self, food: Food) -> None:
        del self.left[food]
        if food is Food.SHIELD:
            self.blocks = 0

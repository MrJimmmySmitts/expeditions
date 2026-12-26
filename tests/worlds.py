"""Small wildernesses, for the tests and ``tools/scenes.py``."""

from __future__ import annotations

from dataclasses import replace

from arcadekit.core import Control
from trekkit.filing import FileGame
from trekkit.land import START, Area, Maker, Place
from trekkit.maps import read

from expeditions.party import FRESH, Stats
from expeditions.wild.expedition import Expedition
from expeditions.wild.land import LAND, SIZE
from expeditions.wild.marsh import MARSH

EMPTY = ("",) * SIZE
ROW = 8
"""The row the party sets off along."""

MIRE = replace(LAND, countries=(replace(MARSH, first=1, chance=1),), patch=1)
"""The wilderness, all marsh from the first ring."""


def maps(rows: dict[Place, tuple[str, ...]]) -> Maker:
    """Return what makes the areas mapped in ``rows``, and leaves every other empty."""

    def make(seed: int, place: Place) -> Area:
        del seed
        origin = (place[0] * SIZE, place[1] * SIZE)
        found = read(rows.get(place, EMPTY), SIZE, LAND.legend, origin)
        return Area(place, {t.cell: t for t in found.things}, dict(found.pickups), found.start)

    return make


def camp(row: str) -> tuple[str, ...]:
    """Return a camp that's empty but for ``row``, the one the party sets off along."""
    return tuple(row if y == ROW else "" for y in range(SIZE))


class Steady(Expedition):
    """An expedition whose party moves every :attr:`steps` steps, whatever the ring."""

    steps = 4

    @property
    def pace(self) -> int:
        """Return :attr:`steps`."""
        return self.steps


def play(
    row: str,
    stats: Stats = FRESH,
    more: dict[Place, tuple[str, ...]] | None = None,
    speed: int = 4,
) -> Steady:
    """Return an expedition set off right in an empty land but for the camp's ``row`` and ``more``.

    ``speed``: the steps between the party's moves (1000 keeps it all but still).
    """
    game = Steady(1, stats, maps({START: camp(row), **(more or {})}))
    game.steps = speed
    tap(game, Control.RIGHT)
    return game


def tap(game: FileGame, control: Control) -> None:
    """Press and let go of ``control``."""
    game.press(control)
    game.release(control)


def steps(game: FileGame, count: int) -> None:
    """Play ``count`` steps."""
    for _ in range(count):
        game.step()

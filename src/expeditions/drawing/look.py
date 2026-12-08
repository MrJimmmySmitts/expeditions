"""The party's colours, from the theme and the outfit, and an adventurer drawn (no toolkit).

An :class:`~expeditions.outfit.Outfit`'s colour takes the place of the theme's
in its part. Worn ground is softened into the theme's surface, so the cells can
still be counted and everything on them read. Each adventurer is a placeholder
until the art comes: a round figure in the party's colour, the leader in front
in its own, ringed.
"""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass
from itertools import pairwise

from arcadekit.vector import Vec
from sketchkit.palette import Palette, mix
from sketchkit.sketch import Sketch

from expeditions.outfit import Outfit

TRAIL_WIDTH = 0.18  # the trail along the party, in cells
GROUND_SOFTENING = 0.65  # how much of the theme's surface worn ground keeps
FIGURE = 0.4  # an adventurer's radius, in cells
RATION = 0.32  # a ration's half width, in cells


@dataclass(frozen=True)
class Look:
    """The colours the party is drawn in (``trail``: ``None`` for none)."""

    party: str
    leader: str
    rations: str
    ground: str
    trail: str | None
    fall: str
    ring: str  # round the leader


def look_of(outfit: Outfit, colours: Palette) -> Look:
    """Return the party's colours: the theme's, with the outfit's in each part it has."""
    ground = mix(colours.surface, colours.track, 0.5)
    if outfit.ground is not None:
        ground = mix(outfit.ground, colours.surface, GROUND_SOFTENING)
    return Look(
        party=outfit.party or mix(colours.primary, colours.surface, 0.25),
        leader=outfit.leader or colours.primary,
        rations=outfit.rations or colours.red,
        ground=ground,
        trail=outfit.trail,
        fall=outfit.fall or colours.red,
        ring=colours.text,
    )


def draw_adventurer(
    sketch: Sketch, corner: tuple[float, float], look: Look, *, leader: bool = False
) -> None:
    """Draw an adventurer in the cell whose top left is ``corner`` (the leader ringed)."""
    x, y = corner
    centre = Vec(x + 0.5, y + 0.5)
    if leader:
        sketch.circle(centre, FIGURE, fill=look.leader, line=look.ring)
    else:
        sketch.circle(centre, FIGURE, fill=look.party)


def draw_ration(sketch: Sketch, corner: tuple[float, float], fill: str) -> None:
    """Draw a ration (a wrapped parcel) in the cell whose top left is ``corner``."""
    x, y = corner
    side = 2 * RATION
    sketch.box(x + 0.5 - RATION, y + 0.5 - RATION, side, side, fill=fill, radius=0.12)


def draw_trail(sketch: Sketch, cells: Iterable[tuple[int, int]], top: float, colour: str) -> None:
    """Draw a line through the middles of the party's ``cells`` (the board ``top`` down)."""
    centres = [Vec(x + 0.5, top + y + 0.5) for x, y in cells]
    width = sketch.pixels(TRAIL_WIDTH)
    for a, b in pairwise(centres):
        sketch.line(a, b, colour=colour, width=width)

"""The wilderness's landmarks: handmade places, each with a chest and the keys to reach it.

The land refuses one whose edge isn't open, or whose chest can't be opened with the keys inside.
"""

from __future__ import annotations

from trekkit.land import Landmark
from trekkit.maps import padded

SIZE = 16
"""Cells across and down an area of the wilderness."""

LANDMARKS = (
    Landmark(
        "The standing boulders",
        2,
        padded(
            SIZE,
            "",
            "",
            "   k",
            "",
            "     ######",
            "     #k   #",
            "     # C  #",
            "     #    D",
            "     #    #",
            "     ######",
            "",
            "  a        a",
        ),
    ),
    Landmark(
        "The abandoned camp",
        3,
        padded(
            SIZE,
            "",
            "",
            "  m      ccc",
            "         cCc",
            "         ccc",
            "",
            "   z",
            "",
            "       ~~~",
            "       ~k~",
            "       ~~~",
            "",
            "  m         a",
        ),
    ),
    Landmark(
        "The goblin warren",
        4,
        padded(
            SIZE,
            "",
            "  k",
            "",
            "    ########",
            "    #  r   #",
            "    # #### #",
            "    # #C # #",
            "    # #  D #",
            "    # #### #",
            "    #k     D",
            "    ########",
            "",
            "            r",
            "  o        k",
        ),
    ),
    Landmark(
        "The troll's lair",
        5,
        padded(
            SIZE,
            "",
            "",
            "  ############",
            "  #V         #",
            "  #          #",
            "  #   C  k   #",
            "  #          #",
            "  #          #",
            "  #   ~  ~   D",
            "  #          #",
            "  ######D#####",
            "",
            "     p",
            "            u",
            "  k",
        ),
    ),
)
"""Each from the ring it's first found in."""

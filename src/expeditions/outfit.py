"""What the party is drawn in, part by part: an :class:`Outfit` (no toolkit).

Each colour takes the place of the theme's for its part (``None``: the
theme's, or, for a trail, nothing). The rules never read it. An app with
cosmetics (such as Number Go Up's prize boxes) fills one in from what the
player wears; on its own, the party is drawn in the theme.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Outfit:
    """The colours worn, by part, as ``#RRGGBB`` (``None``: not worn)."""

    party: str | None = None  # every adventurer but the leader
    leader: str | None = None
    rations: str | None = None
    ground: str | None = None  # softened into the theme's, so the cells still read
    trail: str | None = None  # a line along the party
    fall: str | None = None  # where the expedition ended


PLAIN = Outfit()
"""Nothing worn: the theme's colours."""

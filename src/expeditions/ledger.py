"""Noting a finished game in the save: its score, how far it got, the experience it earns.

:func:`note` changes the :class:`~expeditions.save.Save` and returns what happened
(:class:`Finished`), for the words that announce it (:mod:`expeditions.words`).
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime

from recordkit.entry import Entry, utc_now

from expeditions.classic import Snake
from expeditions.modes import CLASSIC, EXPLORE
from expeditions.progress import level_for, xp_earned
from expeditions.save import RANKING, Save, best
from expeditions.wild.expedition import Expedition


@dataclass(frozen=True)
class Finished:
    """A game just noted: its mode and score against the best, how far, what was learnt."""

    mode: str
    score: int
    best_before: int  # 0 before the first game
    furthest: int  # the furthest ring it reached (0 in the classic)
    chests: int  # chests it opened
    xp: int
    level_before: int
    level_after: int

    @property
    def new_best(self) -> bool:
        """Return whether it scored more than ever before."""
        return self.score > self.best_before

    @property
    def levelled(self) -> bool:
        """Return whether the party went up a level."""
        return self.level_after > self.level_before


def note(save: Save, game: Snake | Expedition, at: datetime | None = None) -> Finished:
    """Note ``game`` in ``save``: its score, how far it got and its experience."""
    mode, furthest, chests = CLASSIC, 0, 0
    if isinstance(game, Expedition):
        mode, furthest, chests = EXPLORE, game.furthest, game.chests
    before = best(save, mode)
    level_before = level_for(save.xp)
    xp = xp_earned(game)
    save.xp += xp
    save.played[mode] = save.played.get(mode, 0) + 1
    entry = Entry(game.score, game.seconds, won=game.won, at=at or utc_now())
    save.records.note(mode, entry, RANKING)
    save.furthest = max(save.furthest, furthest)
    save.chests += chests
    return Finished(
        mode, game.score, before, furthest, chests, xp, level_before, level_for(save.xp)
    )

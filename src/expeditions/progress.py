"""What the game keeps between games when it's an app of its own: :data:`PROGRESSION`.

An expedition earns a point of experience for each ring it reached and two for each chest it
opened; Classic teaches nothing. Levels go up to the one that raises every stat to its most, past
which more would change nothing. The engine keeps the save (:class:`alloengine.keeper.Keeper`):
this, the records, the games played, the furthest ring reached and the chests opened.
"""

from __future__ import annotations

from typing import Any

from alloengine.keeper import Keeper
from alloengine.progress import Most, Noted, PerVariant, Progression, Total
from arcadekit.growth import Levels

from expeditions.modes import CLASSIC, EXPLORE
from expeditions.party import MOST, Party
from expeditions.wild.expedition import Expedition

CHEST_XP = 2


def _reached(game: Any) -> int:
    return game.furthest if isinstance(game, Expedition) else 0


def _opened(game: Any) -> int:
    return game.chests if isinstance(game, Expedition) else 0


XP = Total("xp", lambda game: _reached(game) + CHEST_XP * _opened(game))
CHESTS = Total("chests", _opened)
FURTHEST = Most("furthest", _reached)
PLAYED = PerVariant("played", lambda _game: 1)
LEVELS = Levels(step=2, top=1 + sum(MOST.values()))
"""Level 2 takes 2, level 3 4 more, level 4 6 more, ..."""


def _says(noted: Noted) -> str:
    score, before = noted.entry.score, noted.best.score if noted.best else 0
    chests = _opened(noted.game)
    if noted.variant == EXPLORE:
        said = f"The party got as far as ring {_reached(noted.game)}: {score:,} points"
    else:
        said = f"{score:,} rations"
    said += ", your best yet!" if score > before else f". Your best is {before:,}."
    if chests:
        said += f" {chests} chest{'s' if chests > 1 else ''} opened."
    if noted.xp:
        said += f" +{noted.xp} XP."
    return said + (f" The party reached level {noted.level}!" if noted.levelled else "")


def _records(keeper: Keeper) -> list[str]:
    def line(name: str, mode: str, games: str) -> str:
        top = keeper.records(keeper.spec, mode).best
        played = PLAYED.at(keeper.save, mode)
        return f"{name}: best {top.score if top else 0:,}, {played:,} {games}"

    return [
        line("Explore", EXPLORE, "expeditions"),
        line("Classic", CLASSIC, "games"),
        f"Furthest ring reached: {FURTHEST.total(keeper.save):,}",
        f"Chests opened: {CHESTS.total(keeper.save):,}",
    ]


PROGRESSION = Progression(
    tallies=(PLAYED, FURTHEST, CHESTS), xp=XP, levels=LEVELS,
    player=lambda keeper: Party(keeper.progress.level),
    who="Party", top="as strong as a party gets", says=_says, lines=_records,
    afresh="the party starts afresh", variant_key="mode", older_bests="best",
)  # fmt: skip

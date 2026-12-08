"""What the game says: a finished expedition, the party's level, the records (no toolkit)."""

from __future__ import annotations

from expeditions.ledger import Finished
from expeditions.modes import CLASSIC, EXPLORE
from expeditions.progress import Progress
from expeditions.save import Save


def finished_text(done: Finished) -> str:
    """Return what's said when an expedition, or a classic game, ends."""
    if done.mode == CLASSIC:
        said = f"{done.score:,} rations"
    else:
        said = f"The party got as far as ring {done.furthest}: {done.score:,} points"
    if done.new_best:
        said += ", your best yet!"
    else:
        said += f". Your best is {done.best_before:,}."
    if done.chests:
        said += f" {done.chests} chest" + ("s" if done.chests > 1 else "") + " opened."
    if done.xp:
        said += f" +{done.xp} XP."
    if done.levelled:
        said += f" The party reached level {done.level_after}!"
    return said


def party_text(progress: Progress) -> str:
    """Return the party's level and how far into the next, such as ``Party 3 · 4/6 XP``."""
    if progress.top:
        return f"Party {progress.level} · as strong as a party gets"
    into, needed = progress.into
    return f"Party {progress.level} · {into}/{needed} XP"


def record_lines(save: Save) -> tuple[str, ...]:
    """Return the best scores, games played, the furthest ring and the chests, a line each."""
    explore = save.played.get(EXPLORE, 0)
    classic = save.played.get(CLASSIC, 0)
    return (
        f"Explore: best {save.best.get(EXPLORE, 0):,}, {explore:,} expeditions",
        f"Classic: best {save.best.get(CLASSIC, 0):,}, {classic:,} games",
        f"Furthest ring reached: {save.furthest:,}",
        f"Chests opened: {save.chests:,}",
    )

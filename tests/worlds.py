"""Small open worlds the party's tests share. Not a test module itself (no ``test_`` prefix)."""

from __future__ import annotations

from typing import Any

from arcadekit.core import Control

from expeditions.palette import LIGHT
from expeditions.stats import PartyStats
from expeditions.wild.chunks import CAMP_KEY, Chunk, ChunkKey, Maker
from expeditions.wild.expedition import Expedition
from expeditions.wild.maps import SIZE, read_map
from expeditions.wild.pickups import Food
from expeditions.wild.things import Thing

EMPTY = ("",) * SIZE
START_ROW = 8
START_CELL = (4, START_ROW)  # where ``camp``'s start is


def maps(rows_by_key: dict[ChunkKey, tuple[str, ...]]) -> Maker:
    """Return a maker that reads the given maps, and makes every other chunk empty."""

    def make(seed: int, key: ChunkKey) -> Chunk:
        del seed
        read = read_map(rows_by_key.get(key, EMPTY), (key[0] * SIZE, key[1] * SIZE))
        return Chunk(key, {t.cell: t for t in read.things}, dict(read.food), read.start)

    return make


def camp(row: str) -> tuple[str, ...]:
    """Return a camp that's empty but for ``row``, the start's row (the start at x 4)."""
    return tuple(row if y == START_ROW else "" for y in range(SIZE))


class Steady(Expedition):
    """A run whose party moves every :attr:`steps` steps, whatever the ring."""

    steps = 4

    @property
    def pace(self) -> int:
        """Return the steps between moves: :attr:`steps`."""
        return self.steps


def play(
    row: str,
    stats: PartyStats | None = None,
    more: dict[ChunkKey, tuple[str, ...]] | None = None,
    speed: int = 4,
) -> Steady:
    """Return a run in an empty world but for the camp's ``row`` and ``more``, set off right.

    ``speed``: the steps between the party's moves (1000 keeps it all but still).
    """
    game = Steady(1, stats, maker=maps({CAMP_KEY: camp(row), **(more or {})}))
    game.steps = speed
    tap(game, Control.RIGHT)
    return game


def tap(game: Expedition, control: Control) -> None:
    """Press and let go of ``control``."""
    game.press(control)
    game.release(control)


def steps(game: Expedition, count: int) -> None:
    """Play ``count`` steps."""
    for _ in range(count):
        game.step()


class Recorder:
    """A sketch that notes what it's asked to draw."""

    def __init__(self, colours: Any = LIGHT) -> None:
        self.colours = colours
        self.marks: list[tuple[str, tuple[Any, ...], dict[str, Any]]] = []

    def __getattr__(self, name: str) -> Any:
        def mark(*args: Any, **kwargs: Any) -> float:
            self.marks.append((name, args, kwargs))
            return 10.0

        return mark

    def named(self, name: str) -> list[tuple[Any, ...]]:
        return [args for kind, args, _ in self.marks if kind == name]

    def words(self) -> list[str]:
        return [args[2] for args in self.named("text")]


def have(game: Expedition, food: Food) -> None:
    """Give the party ``food``'s effect, as eating it does."""
    game.effects.start(food, food.steps, food.blocks)


def way_of(enemy: Thing) -> tuple[int, int]:
    """Return the way ``enemy`` is going."""
    assert enemy.walk is not None
    return enemy.walk.way


def put(game: Expedition, *things: Thing) -> None:
    """Put ``things`` into the run's world."""
    for thing in things:
        game.world.chunk_at(thing.cell).things[thing.cell] = thing

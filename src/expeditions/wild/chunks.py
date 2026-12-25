"""The open world's chunks: where each is and how hard, and making one (no toolkit).

The world is made of :data:`~expeditions.wild.maps.SIZE` square
chunks. The one at (0, 0) is the camp; any other is made from the run's seed and
its own place, with its own randomness, so it comes out the same whichever way
the party comes at it, and the game's randomness (the enemies' moves) is left
alone.

A chunk's **ring** is how many chunks it is from the camp: the larger of across
and down. Further out there are more enemies, then tougher ones, more boulders and
fewer rations; berries and the rarer pickups (:data:`TREATS`) come in as rations
run short. Boulders come in short clumps that never touch the chunk's edge, so
every edge is open and joins its neighbour's; a clump that would cut any cell
off is taken back. Now and then a chunk is a handmade landmark instead
(:mod:`expeditions.wild.landmarks`).
"""

from __future__ import annotations

import random
from collections import deque
from collections.abc import Callable
from dataclasses import dataclass, field

from expeditions.wild.enemies import WAYS
from expeditions.wild.landmarks import landmark_for
from expeditions.wild.maps import CAMP, SIZE, TREASURE, read_map
from expeditions.wild.pickups import Food
from expeditions.wild.things import Cell, Kind, Thing

ChunkKey = tuple[int, int]
"""A chunk's place: (across, down), in chunks from the camp."""
CAMP_KEY: ChunkKey = (0, 0)
MOST_CLUMPS = 4
MOST_ENEMIES = 3
TREASURE_FROM = 2  # the first ring with treasure caches
TREASURE_CHANCE = 0.25
TROLL_FROM = 4  # the first ring with the odd troll
TROLL_CHANCE = 0.1
CAST = ((Kind.WOLF, 1), (Kind.CROW, 2), (Kind.BEETLE, 2), (Kind.GOBLIN, 3))
"""Each wandering enemy, and the first ring it's found in."""
BERRIES_MORE_FROM = 4  # the first ring with berries more, as rations run short
TREATS = (
    (Food.TONIC, 2, 0.2),
    (Food.SHIELD, 2, 0.2),
    (Food.FEAST, 3, 0.15),
    (Food.TRINKET, 3, 0.2),
)
"""Each rarer pickup, the first ring it's found in, and the chance a chunk has one."""


@dataclass
class Chunk:
    """One chunk of the world as it is now: its things and food (all the pickups), by cell.

    ``start`` is where the party's head starts, in the camp.
    """

    key: ChunkKey
    things: dict[Cell, Thing] = field(default_factory=dict)
    food: dict[Cell, Food] = field(default_factory=dict)
    start: Cell | None = None


Maker = Callable[[int, ChunkKey], Chunk]
"""Makes a world's chunk from the run's seed and the chunk's place."""


def chunk_of(cell: Cell) -> ChunkKey:
    """Return the place of the chunk ``cell`` is in."""
    x, y = cell
    return x // SIZE, y // SIZE


def ring_of(key: ChunkKey) -> int:
    """Return how many chunks ``key`` is from the camp: the larger of across and down."""
    return max(abs(key[0]), abs(key[1]))


def make_chunk(seed: int, key: ChunkKey) -> Chunk:
    """Return the chunk at ``key`` as a run with ``seed`` first finds it."""
    landmark = landmark_for(seed, ring_of(key), str(key))
    if key == CAMP_KEY:
        rows = CAMP
    elif landmark is not None:
        rows = landmark.rows
    else:
        rng = random.Random(f"{seed}:{key}")  # noqa: S311 - a game's chunk, seeded to repeat
        rows = generate(ring_of(key), rng)
    origin = (key[0] * SIZE, key[1] * SIZE)
    read = read_map(rows, origin)
    things = {thing.cell: thing for thing in read.things}
    if key != CAMP_KEY:
        turns = random.Random(f"{seed}:{key}:ways")  # noqa: S311 - a game, seeded to repeat
        for thing in things.values():
            if thing.walk is not None:
                thing.walk.way = turns.choice(WAYS)
    return Chunk(key, things, dict(read.food), read.start)


def generate(ring: int, rng: random.Random) -> tuple[str, ...]:
    """Return the map of a chunk in ``ring`` (1 or more), drawn from ``rng``."""
    grid = [[" "] * SIZE for _ in range(SIZE)]
    for _ in range(min(ring, MOST_CLUMPS - 1) + rng.randrange(2)):
        _add_clump(grid, rng)
    _scatter(grid, rng, Kind.CACHE.char, 1 + rng.randrange(2))
    if ring >= TREASURE_FROM and rng.random() < TREASURE_CHANCE:
        _scatter(grid, rng, TREASURE, 1)
    _scatter(grid, rng, Kind.BRAMBLE.char, rng.randrange(2))
    if ring >= TREASURE_FROM:
        _scatter(grid, rng, Kind.VINES.char, rng.randrange(2))
    _scatter(grid, rng, Food.RATION.char, max(3 - ring // 2, 1) + rng.randrange(2))
    cast = [kind for kind, first in CAST if ring >= first]
    for _ in range(min(ring // 3 + rng.randrange(2), MOST_ENEMIES)):
        _scatter(grid, rng, rng.choice(cast).char, 1)
    if ring >= TROLL_FROM and rng.random() < TROLL_CHANCE:
        _scatter(grid, rng, Kind.TROLL.char, 1)
    _scatter(grid, rng, Food.BERRIES.char, rng.randrange(2) + (ring >= BERRIES_MORE_FROM))
    for food, first, chance in TREATS:
        if ring >= first and rng.random() < chance:
            _scatter(grid, rng, food.char, 1)
    return tuple("".join(row).rstrip() for row in grid)


def _scatter(grid: list[list[str]], rng: random.Random, char: str, count: int) -> None:
    free = [(x, y) for y in range(SIZE) for x in range(SIZE) if grid[y][x] == " "]
    for x, y in rng.sample(free, min(count, len(free))):
        grid[y][x] = char


def _add_clump(grid: list[list[str]], rng: random.Random) -> None:
    """Add a short line of boulders, or an L, inside the edge, unless it cuts a cell off."""
    length = rng.randrange(2, 6)
    across = rng.random() < 0.5
    x = rng.randrange(1, SIZE - 1 - (length if across else 0))
    y = rng.randrange(1, SIZE - 1 - (0 if across else length))
    cells = [(x + i, y) if across else (x, y + i) for i in range(length)]
    if rng.random() < 0.3:  # an L: one more cell off its last, the other way
        last_x, last_y = cells[-1]
        cells.append((last_x, last_y + 1) if across else (last_x + 1, last_y))
    if any(not (0 < cx < SIZE - 1 and 0 < cy < SIZE - 1) for cx, cy in cells):
        return
    if any(grid[cy][cx] != " " for cx, cy in cells):
        return
    for cx, cy in cells:
        grid[cy][cx] = Kind.BOULDER.char
    if not all_reachable(grid):
        for cx, cy in cells:
            grid[cy][cx] = " "


def all_reachable(grid: list[list[str]] | tuple[str, ...]) -> bool:
    """Return whether every cell of a chunk's map that isn't a boulder joins its edge.

    The corner (0, 0) is never a boulder, and the edge is all open, so reaching
    every open cell from it means reaching every one from any neighbour.
    """
    open_cells = {
        (x, y)
        for y in range(SIZE)
        for x in range(SIZE)
        if x >= len(grid[y]) or grid[y][x] != Kind.BOULDER.char
    }
    seen = {(0, 0)}
    queue = deque([(0, 0)])
    while queue:
        x, y = queue.popleft()
        for step in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if step in open_cells and step not in seen:
                seen.add(step)
                queue.append(step)
    return seen == open_cells

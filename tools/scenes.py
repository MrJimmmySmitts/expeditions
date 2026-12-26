"""The scenes ``task record`` plays (see ``alloengine.recording``): expeditions of every sort.

Whole runs in the open world, led by a hand that steers for food and keys, bumps into things now
and then, and heads out for harder rings; every kind of thing run into by parties of different
levels; each enemy loose round a party, with each pickup and none; every landmark; and the
classic, eaten through, walked into a wall and walked into itself.
"""

from __future__ import annotations

import random
import sys
from collections.abc import Iterator
from functools import partial
from pathlib import Path
from typing import cast

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tests"))

from alloengine.recording import Look, Scene
from arcadekit.core import STEPS_A_SECOND, Control
from arcadekit.paths import Cell
from sketches import Recorder
from sketchkit.sketch import Sketch
from trekkit.land import START
from trekkit.pickups import Pickup, have
from trekkit.snake import SnakeGame
from trekkit.things import Kind, Thing
from trekkit.ways import ARROWS, Way, apart
from trekkit.worn import PLAIN, Worn
from worlds import EMPTY, MIRE, Steady, camp, maps, play, steps, tap

from expeditions.drawing import draw
from expeditions.modes import CLASSIC, EXPLORE, FIELD, make
from expeditions.palette import DARK, LIGHT
from expeditions.party import Party, for_level
from expeditions.wild.expedition import Expedition
from expeditions.wild.landmarks import LANDMARKS
from expeditions.wild.marsh import SHRINE
from expeditions.wild.pickups import PICKUPS, RATION, SHIELD, TONIC, TRINKET
from expeditions.wild.things import ENEMIES, KEY, KINDS, TREASURE

RUN, ARENA, SNAKE = 90, 20, 60  # seconds
LEVELS = (1, 2, 3, 5, 8, 13)  # a fresh party, one point of Might, of Armour, ... , every stat full
WORN = Worn(party="#112233", leader="#445566", food="#778899", ground="#aabbcc",
            trail="#ddeeff", fall="#123456")  # fmt: skip
OUT = (Control.RIGHT, Control.DOWN, Control.LEFT, Control.UP)
PLACES = (*LANDMARKS, SHRINE)
SIGHT = 9  # how far off the hand sees food, in cells


Game = SnakeGame | Expedition


def state(game: Game, whole: bool = False) -> str:
    """Return all that's going on; with ``whole``, everything in the world found so far too."""
    line, fell = game.line, game.fell
    said: list[object] = [
        game.phase.name, game.score, game.won, list(line.cells), line.way.name,
        [way.name for way in line.turns], fell and (fell.cell, fell.into),
        game.random.getstate()[1][-1],
    ]  # fmt: skip
    if isinstance(game, SnakeGame):
        said.append(game.food)
        return repr(said)
    had = game.had
    said += [
        line.grow, game.stall, game._again, game.slowed, game.bumped, game.keys, game.chests,
        game.furthest, game.window.corner, game.pace, had.charges_left(SHIELD),
        [(pickup.name, left) for pickup, left in had.shown(PICKUPS)],
        [pickup.name for pickup in PICKUPS if had.on(pickup)],
        [_thing(thing) for thing in game.ground.walkers(line.head)],
    ]  # fmt: skip
    if whole:
        said += [
            (place, [_thing(area.things[cell]) for cell in sorted(area.things)],
             [(cell, area.pickups[cell].name) for cell in sorted(area.pickups)])
            for place, area in sorted(game.world.areas.items())
        ]  # fmt: skip
    return repr(said)


def _thing(thing: Thing) -> tuple[object, ...]:
    walk = thing.walk
    going = (walk.way.value, walk.rest, walk.since_move) if walk else ()
    return (thing.kind.name, thing.cell, thing.health, *going)


def seen(game: Game, *, dark: bool = False) -> Look:
    """Return what's drawn of ``game``."""
    sketch = Recorder(DARK if dark else LIGHT)
    draw(cast(Sketch, sketch), game)
    return Look(repr(sketch.marks))


def watched(game: Game, seconds: int, lead: random.Random | None = None,
            out: Control = Control.RIGHT) -> Iterator[str | Look]:  # fmt: skip
    """Play ``game`` for ``seconds``, led by a hand that chooses by ``lead`` (none: left alone)."""
    for step in range(seconds * STEPS_A_SECOND):
        if lead is not None and step % 12 == 0:
            steer(game, lead, out)
        game.step()
        yield state(game, whole=step % 60 == 0)
        if step % 30 == 0:
            yield seen(game, dark=step % 60 == 0)
        if game.over:
            yield state(game, whole=True)
            yield seen(game)
            return


def steer(game: Game, lead: random.Random, out: Control) -> None:
    """Press the arrow for the best way on, or now and then any that doesn't end it."""
    line = game.line
    if lead.random() < 0.03:
        control = lead.choice(OUT)
        if ARROWS[control].beyond(line.head) not in line.cells:
            tap(game, control)
        return
    wanted = _wanted(game)
    best, most = None, -1e9
    for control, way in ARROWS.items():
        cell = way.beyond(line.head)
        if cell in line.cells or not _open(game, cell):
            continue
        worth = lead.random() + (0.6 if control is out else 0) + 100 * _room(game, cell)
        if wanted is not None:
            worth -= apart(wanted, cell)
        if worth > most:
            best, most = control, worth
    if best is not None and ARROWS[best] is not line.way:
        tap(game, best)


def _room(game: Game, cell: Cell) -> int:
    """Return how many cells can be reached from ``cell``, as far as the party's length."""
    body, enough = set(game.line.cells), len(game.line.cells) + 4
    found, edge = {cell}, [cell]
    while edge and len(found) < enough:
        here = edge.pop(0)
        for way in ARROWS.values():
            beside = way.beyond(here)
            if beside not in found and beside not in body and _open(game, beside):
                found.add(beside)
                edge.append(beside)
    return min(len(found), enough)


def _open(game: Game, cell: Cell) -> bool:
    if isinstance(game, SnakeGame):
        return 0 <= cell[0] < FIELD.columns and 0 <= cell[1] < FIELD.rows
    thing = game.ground.thing_at(cell)
    return thing is None or not thing.kind.solid or (thing.kind.locked and game.keys > 0)


def _wanted(game: Game) -> Cell | None:
    """Return the nearest thing worth going for: a ration, a key, or a lock with a key held."""
    if isinstance(game, SnakeGame):
        return game.food
    head = game.line.head
    found = list(game.ground.pickups(head))
    for area in game.world.around(head):
        found += [thing.cell for thing in area.things.values()
                  if thing.kind is KEY or (thing.kind.locked and game.keys)]  # fmt: skip
    near = [(apart(cell, head), cell) for cell in found]
    near = [item for item in near if item[0] <= SIGHT]
    return min(near)[1] if near else None


def run(seed: int, level: int, worn: Worn) -> Iterator[str | Look]:
    """Lead a party of ``level`` out into the world of ``seed``, the way the seed says."""
    game = make(seed, EXPLORE, Party(level, worn))
    return watched(game, RUN, random.Random(seed), OUT[seed % 4])


def bumped(kind: Kind, level: int) -> Iterator[str | Look]:
    """Run a party into three of ``kind`` in a row and press on, with a key if it's locked."""
    game = play("    S" + (KEY.mark if kind.locked else " ") + f" {kind.mark} " * 3,
                for_level(level), speed=20)  # fmt: skip
    return watched(game, ARENA)


def treasure(level: int, pickup: Pickup | None) -> Iterator[str | Look]:
    """Run a party into a treasure cache, having had ``pickup``."""
    game = play("    S", for_level(level), speed=20)
    for cell in ((10, 8), (12, 8)):
        game.ground.put(Thing(TREASURE, cell))
    if pickup:
        have(game.had, pickup)
    return watched(game, ARENA)


def arena(enemy: Kind, pickup: Pickup | None, level: int) -> Iterator[str | Look]:
    """Let four of ``enemy`` loose round a party walking about, given ``pickup`` now and then."""
    seed = ENEMIES.index(enemy) * 10 + 70 + level
    game = Steady(seed, for_level(level), maps({START: camp("    S")}))
    game.steps, game.line.grow = 24, 12
    for cell in ((9, 5), (2, 11), (12, 12), (1, 3)):
        game.ground.put(Thing(enemy, cell))
    for cell in ((8, 3), (3, 13), (14, 9), (11, 2)):
        game.ground.leave(cell, pickup or RATION)
    lead = random.Random(seed)
    tap(game, Control.RIGHT)
    for step in range(ARENA * STEPS_A_SECOND):
        if step % 24 == 0:
            tap(game, lead.choice(OUT))
        if pickup and step % (6 * STEPS_A_SECOND) == 0:
            have(game.had, pickup)
        game.step()
        yield state(game, whole=step % 60 == 0)
        if step % 30 == 0:
            yield seen(game)
        if game.over:
            yield seen(game)
            return


def landmark(number: int, level: int) -> Iterator[str | Look]:
    """Lead a party with a key or two through a landmark, beside the camp."""
    here = maps({START: camp("    S"), (1, 0): PLACES[number].rows, (2, 0): EMPTY})
    game = Expedition(number, for_level(level), here)
    game.keys, game.line.grow = 1, 10
    return watched(game, RUN, random.Random(number * 7 + level), Control.RIGHT)


def marsh(seed: int, level: int) -> Iterator[str | Look]:
    """Lead a party of ``level`` out into a world that's all marsh past the camp."""
    game = Expedition(seed, for_level(level), MIRE.area)
    return watched(game, RUN, random.Random(seed), OUT[seed % 4])


def classic(seed: int, worn: Worn) -> Iterator[str | Look]:
    """Play the classic for its rations."""
    return watched(make(seed, CLASSIC, Party(worn=worn)), SNAKE, random.Random(seed))


def turned(presses: tuple[Control, ...]) -> Iterator[str | Look]:
    """Play the classic, eight long, with only ``presses``, a move apart, till it crashes."""
    game = SnakeGame(3, FIELD)
    x, y = game.line.tail
    game.line.cells.extend((x - i, y) for i in range(1, 6))
    for control in presses:
        tap(game, control)
        for _ in range(16):
            game.step()
            yield state(game)
    yield from watched(game, SNAKE)


def filled() -> Iterator[str | Look]:
    """Eat the classic's last ration, with every other cell taken."""
    game = SnakeGame(5, FIELD)
    rows = [[(x, y) for x in range(FIELD.columns)][:: 1 if y % 2 else -1]
            for y in range(FIELD.rows)]  # fmt: skip
    path = [cell for row in rows for cell in row]  # to and fro, from the top right
    game.line.cells.clear()
    game.line.cells.extend(path[1:])
    game.food, game.line.way = path[0], Way.RIGHT
    game.start()
    yield from watched(game, 2)


def knotted() -> Iterator[str | Look]:
    """Have a long party in the open walk into itself."""
    game = play("    S", speed=10)
    game.line.grow = 8
    steps(game, 120)
    for control in (Control.DOWN, Control.LEFT, Control.UP):
        tap(game, control)
        steps(game, 10)
        yield state(game)
    yield from watched(game, 5)


SCENES: dict[str, Scene] = {
    **{f"run {seed}, level {LEVELS[seed % 6]}":
       partial(run, seed, LEVELS[seed % 6], WORN if seed % 5 == 0 else PLAIN)
       for seed in range(24)},
    **{f"into {kind.name}, level {level}": partial(bumped, kind, level)
       for kind in KINDS if kind is not TREASURE for level in (1, 3, 13)},
    **{f"treasure, {pickup.name if pickup else 'nothing'} had, level {level}":
       partial(treasure, level, pickup)
       for pickup in (None, TONIC, SHIELD) for level in (1, 2, 13)},
    **{f"{kind.name}s loose, {pickup.name if pickup else 'nothing'} had, level {level}":
       partial(arena, kind, pickup, level)
       for kind in ENEMIES
       for pickup in (None, TONIC, SHIELD, TRINKET) for level in (1, 13)},
    **{f"{place.name}, level {level}": partial(landmark, number, level)
       for number, place in enumerate(PLACES) for level in (1, 5, 13)},
    **{f"marsh {seed}, level {level}": partial(marsh, seed, level)
       for seed in range(4) for level in (3, 13)},
    **{f"classic {seed}": partial(classic, seed, WORN if seed == 2 else PLAIN)
       for seed in range(4)},
    "classic, into a wall": partial(turned, (Control.UP,)),
    "classic, doubled back": partial(turned, (Control.UP, Control.LEFT, Control.DOWN)),
    "classic, every cell filled": filled,
    "into itself": knotted,
}  # fmt: skip
"""Every scene, by its name."""

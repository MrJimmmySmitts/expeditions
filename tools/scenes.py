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
from sketchkit.sketch import Sketch
from worlds import EMPTY, Recorder, Steady, camp, have, maps, play, put, steps, tap

from expeditions.classic import COLUMNS, ROWS, WAYS, Snake
from expeditions.drawing.wild import draw_game
from expeditions.modes import CLASSIC, EXPLORE, make
from expeditions.outfit import Outfit
from expeditions.palette import DARK, LIGHT
from expeditions.party import Party
from expeditions.stats import for_level
from expeditions.wild.chunks import CAMP_KEY
from expeditions.wild.expedition import Expedition
from expeditions.wild.landmarks import LANDMARKS
from expeditions.wild.pickups import Food
from expeditions.wild.things import Kind, Thing, treasure_cache

RUN, ARENA, SNAKE = 90, 20, 60  # seconds
LEVELS = (1, 2, 3, 5, 8, 13)  # a fresh party, one point of Might, of Armour, ... , every stat full
WORN = Outfit(party="#112233", leader="#445566", rations="#778899", ground="#aabbcc",
              trail="#ddeeff", fall="#123456")  # fmt: skip
OUT = (Control.RIGHT, Control.DOWN, Control.LEFT, Control.UP)
SIGHT = 9  # how far off the hand sees food, in cells


def state(game: Snake | Expedition, whole: bool = False) -> str:
    """Return all that's going on; with ``whole``, everything in the world found so far too."""
    said: list[object] = [
        game.phase.name, game.score, game.won, list(game.body), game.way.name,
        [way.name for way in game.turns], game.crash, game.random.getstate()[1][-1],
    ]  # fmt: skip
    if isinstance(game, Expedition):
        said += [
            game.grow, game.stall, game.bash_now, game.slow, game.bumped, game.keys, game.chests,
            game.furthest, game.view, game.pace, game.effects.charges_left(Food.SHIELD),
            [(food.name, left) for food, left in game.effects.shown(Food)],
            [food.name for food in Food if game.effects.on(food)],
            [_thing(thing) for thing in game.enemies],
        ]  # fmt: skip
        if whole:
            said += [
                (key, [_thing(chunk.things[cell]) for cell in sorted(chunk.things)],
                 [(cell, chunk.food[cell].name) for cell in sorted(chunk.food)])
                for key, chunk in sorted(game.world.chunks.items())
            ]  # fmt: skip
    else:
        said.append(game.ration)
    return repr(said)


def _thing(thing: Thing) -> tuple[object, ...]:
    walk = thing.walk
    going = (walk.way, walk.rest, walk.since_move) if walk else ((1, 0), 0, 0)
    return (thing.kind.name, thing.cell, thing.health, thing.toughness, thing.treasure, *going)


def seen(game: Snake | Expedition, *, dark: bool = False) -> Look:
    """Return what's drawn of ``game``."""
    sketch = Recorder(DARK if dark else LIGHT)
    draw_game(cast(Sketch, sketch), game)
    return Look(repr(sketch.marks))


def watched(game: Snake | Expedition, seconds: int, lead: random.Random | None = None,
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


def steer(game: Snake | Expedition, lead: random.Random, out: Control) -> None:
    """Press the arrow for the best way on, or now and then any that doesn't end it."""
    x, y = game.head
    if lead.random() < 0.03:
        control = lead.choice(OUT)
        if (x + WAYS[control].across, y + WAYS[control].down) not in game.body:
            tap(cast(Expedition, game), control)
        return
    wanted = _wanted(game)
    best, most = None, -1e9
    for control, way in WAYS.items():
        cell = (x + way.across, y + way.down)
        if cell in game.body or not _open(game, cell):
            continue
        worth = lead.random() + (0.6 if control is out else 0) + 100 * _room(game, cell)
        if wanted is not None:
            worth -= abs(wanted[0] - cell[0]) + abs(wanted[1] - cell[1])
        if worth > most:
            best, most = control, worth
    if best is not None and WAYS[best] is not game.way:
        tap(cast(Expedition, game), best)


def _room(game: Snake | Expedition, cell: tuple[int, int]) -> int:
    """Return how many cells can be reached from ``cell``, as far as the party's length."""
    body, enough = set(game.body), len(game.body) + 4
    found, edge = {cell}, [cell]
    while edge and len(found) < enough:
        x, y = edge.pop(0)
        for way in WAYS.values():
            beside = (x + way.across, y + way.down)
            if beside not in found and beside not in body and _open(game, beside):
                found.add(beside)
                edge.append(beside)
    return min(len(found), enough)


def _open(game: Snake | Expedition, cell: tuple[int, int]) -> bool:
    if isinstance(game, Snake):
        return 0 <= cell[0] < COLUMNS and 0 <= cell[1] < ROWS
    thing = game.thing_at(cell)
    return thing is None or not thing.kind.solid or (thing.kind.locked and game.keys > 0)


def _wanted(game: Snake | Expedition) -> tuple[int, int] | None:
    """Return the nearest thing worth going for: a ration, a key, or a lock with a key held."""
    if isinstance(game, Snake):
        return game.ration
    x, y = game.head
    found = list(game.food_in_sight())
    for chunk in game.world.around(game.head):
        found += [thing.cell for thing in chunk.things.values()
                  if thing.kind is Kind.KEY or (thing.kind.locked and game.keys)]  # fmt: skip
    near = [(abs(cx - x) + abs(cy - y), (cx, cy)) for cx, cy in found]
    near = [item for item in near if item[0] <= SIGHT]
    return min(near)[1] if near else None


def run(seed: int, level: int, worn: Outfit | None) -> Iterator[str | Look]:
    """Lead a party of ``level`` out into the world of ``seed``, the way the seed says."""
    party = Party(level=level, outfit=worn) if worn else Party(level=level)
    return watched(make(seed, EXPLORE, party), RUN, random.Random(seed), OUT[seed % 4])


def bumped(thing: Kind, level: int) -> Iterator[str | Look]:
    """Run a party into three of ``thing`` in a row and press on, with a key if it's locked."""
    game = play("    S" + (Kind.KEY.char if thing.locked else " ") + f" {thing.char} " * 3,
                for_level(level), speed=20)  # fmt: skip
    return watched(game, ARENA)


def treasure(level: int, food: Food | None) -> Iterator[str | Look]:
    """Run a party into a treasure cache, having had ``food``."""
    game = play("    S", for_level(level), speed=20)
    put(game, treasure_cache((10, 8)), treasure_cache((12, 8)))
    if food:
        have(game, food)
    return watched(game, ARENA)


def arena(enemy: Kind, food: Food | None, level: int) -> Iterator[str | Look]:
    """Let four of ``enemy`` loose round a party walking about, ``food`` had every few seconds."""
    seed = list(Kind).index(enemy) * 10 + level
    game = Steady(seed, for_level(level), maker=maps({CAMP_KEY: camp("    S")}))
    game.steps, game.grow = 24, 12
    put(game, *[Thing(enemy, cell) for cell in ((9, 5), (2, 11), (12, 12), (1, 3))])
    for cell in ((8, 3), (3, 13), (14, 9), (11, 2)):
        game.add_food(cell, food or Food.RATION)
    lead = random.Random(seed)
    tap(game, Control.RIGHT)
    for step in range(ARENA * STEPS_A_SECOND):
        if step % 24 == 0:
            tap(game, lead.choice(OUT))
        if food and step % (6 * STEPS_A_SECOND) == 0:
            have(game, food)
        game.step()
        yield state(game, whole=step % 60 == 0)
        if step % 30 == 0:
            yield seen(game)
        if game.over:
            yield seen(game)
            return


def landmark(number: int, level: int) -> Iterator[str | Look]:
    """Lead a party with a key or two through a landmark, beside the camp."""
    here = maps({CAMP_KEY: camp("    S"), (1, 0): LANDMARKS[number].rows, (2, 0): EMPTY})
    game = Expedition(number, for_level(level), maker=here)
    game.keys, game.grow = 1, 10
    return watched(game, RUN, random.Random(number * 7 + level), Control.RIGHT)


def classic(seed: int, worn: Outfit | None) -> Iterator[str | Look]:
    """Play the classic for its rations."""
    party = Party(outfit=worn) if worn else Party()
    return watched(make(seed, CLASSIC, party), SNAKE, random.Random(seed))


def turned(presses: tuple[Control, ...]) -> Iterator[str | Look]:
    """Play the classic, eight long, with only ``presses``, a move apart, till it crashes."""
    game = Snake(3)
    x, y = game.body[-1]
    game.body.extend((x - i, y) for i in range(1, 6))
    for control in presses:
        game.press(control)
        game.release(control)
        for _ in range(16):
            game.step()
            yield state(game)
    yield from watched(game, SNAKE)


def filled() -> Iterator[str | Look]:
    """Eat the classic's last ration, with every other cell taken."""
    game = Snake(5)
    rows = [[(x, y) for x in range(COLUMNS)][:: 1 if y % 2 else -1] for y in range(ROWS)]
    path = [cell for row in rows for cell in row]  # to and fro, from the top right
    game.body.clear()
    game.body.extend(path[1:])
    game.ration, game.way = path[0], WAYS[Control.RIGHT]
    game.start()
    yield from watched(game, 2)


def knotted() -> Iterator[str | Look]:
    """Have a long party in the open walk into itself."""
    game = play("    S", speed=10)
    game.grow = 8
    steps(game, 120)
    for control in (Control.DOWN, Control.LEFT, Control.UP):
        tap(game, control)
        steps(game, 10)
        yield state(game)
    yield from watched(game, 5)


SCENES: dict[str, Scene] = {
    **{f"run {seed}, level {LEVELS[seed % 6]}":
       partial(run, seed, LEVELS[seed % 6], WORN if seed % 5 == 0 else None)
       for seed in range(24)},
    **{f"into {kind.label}, level {level}": partial(bumped, kind, level)
       for kind in Kind for level in (1, 3, 13)},
    **{f"treasure, {food.label if food else 'nothing'} had, level {level}":
       partial(treasure, level, food)
       for food in (None, Food.TONIC, Food.SHIELD) for level in (1, 2, 13)},
    **{f"{kind.label}s loose, {food.label if food else 'nothing'} had, level {level}":
       partial(arena, kind, food, level)
       for kind in Kind if kind.enemy
       for food in (None, Food.TONIC, Food.SHIELD, Food.TRINKET) for level in (1, 13)},
    **{f"{place.name}, level {level}": partial(landmark, number, level)
       for number, place in enumerate(LANDMARKS) for level in (1, 5, 13)},
    **{f"classic {seed}": partial(classic, seed, WORN if seed == 2 else None)
       for seed in range(4)},
    "classic, into a wall": partial(turned, (Control.UP,)),
    "classic, doubled back": partial(turned, (Control.UP, Control.LEFT, Control.DOWN)),
    "classic, every cell filled": filled,
    "into itself": knotted,
}  # fmt: skip
"""Every scene, by its name."""

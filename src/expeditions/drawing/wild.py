"""The wilderness drawn: placeholder shapes for the cast until the art comes (no toolkit).

Only what's in the view is drawn (:mod:`expeditions.wild.view`), each cell
where it falls in the view. A line above it says the ring the leader is in, the
furthest reached, and the party's size; a line under it, the effects on the
party and the seconds each has left, or else what the level gives it. The chequer
stays with the screen, so a view that moves changes only the things on it (the
phone sends only what changed). Everything is drawn in an order that holds from
frame to frame, the cast's enemies last, so an enemy moving doesn't shift what's
drawn after it. Each thing is a plain shape in a colour, with a letter for an
enemy and dots for health still to take, and each pickup a shape of its own, so
the cast reads at a glance on a phone. The party shows where it's stalled.
:func:`draw_game` draws either mode, for the screens' spec.
"""

from __future__ import annotations

from arcadekit.vector import Vec
from sketchkit.palette import Palette
from sketchkit.sketch import XY, Sketch

from expeditions.classic import COLUMNS, ROWS, Snake
from expeditions.drawing import classic
from expeditions.drawing.look import (
    FIGURE,
    Look,
    draw_adventurer,
    draw_ration,
    draw_trail,
    look_of,
)
from expeditions.wild.expedition import BOTTOM, TOP, Expedition
from expeditions.wild.pickups import Food
from expeditions.wild.things import Cell, Kind, Thing
from expeditions.wild.view import in_view

GAP = 0.08  # between cells, in cells
PIP = 0.08  # a health dot's radius, in cells
LETTERS = {
    Kind.WOLF: "w",
    Kind.BEETLE: "B",
    Kind.CROW: "c",
    Kind.GOBLIN: "g",
    Kind.TROLL: "T",
}


def draw_game(sketch: Sketch, game: Snake | Expedition) -> None:
    """Draw either mode: Explore, or the classic."""
    if isinstance(game, Expedition):
        draw(sketch, game)
    else:
        classic.draw(sketch, game)


def header_text(game: Expedition) -> tuple[str, str, str]:
    """Return the line above the view: the leader's ring, the furthest, the party's size.

    The keys held join the furthest ring, when there are any.
    """
    furthest = f"Furthest ring {game.furthest}"
    if game.keys:
        furthest += f" · {game.keys} key" + ("s" if game.keys > 1 else "")
    return f"Ring {game.ring}", furthest, f"Party {game.length}"


def footer_text(game: Expedition) -> str:
    """Return the line under the view: the effects on and their seconds, or the level's stats.

    One that blocks says how many blocks it has left too.
    """
    shown = game.effects.shown(Food)
    if not shown:
        return game.stats.summary
    parts = []
    for food, seconds in shown:
        blocks = game.effects.charges_left(food)
        parts.append(f"{food.label} {seconds}s" + (f", {blocks} blocks" if blocks else ""))
    return " · ".join(parts)


def draw(sketch: Sketch, game: Expedition) -> None:
    """Draw the line above the view, the view's cells, things and food, and the party."""
    colours = sketch.colours
    _header(sketch, game)
    sketch.text(
        COLUMNS / 2,
        TOP + ROWS + BOTTOM / 2,
        footer_text(game),
        colour=colours.amber if game.effects.left else colours.muted,
        points=sketch.points(0.5),
        bold=bool(game.effects.left),
    )
    sketch.frame(0, TOP, COLUMNS, ROWS)
    look = look_of(game.outfit, colours)
    for row in range(ROWS):
        for column in range(row % 2, COLUMNS, 2):  # a faint chequer to count cells by
            sketch.box(column, TOP + row, 1, 1, fill=look.ground)
    still, enemies, food = _in_view(game)
    for thing in still:
        _thing(sketch, thing, _place(game, thing.cell))
    for cell, eaten in food:
        _food(sketch, eaten, _place(game, cell), look)
    for thing in enemies:
        _thing(sketch, thing, _place(game, thing.cell))
    _party(sketch, game, look)


def _in_view(game: Expedition) -> tuple[list[Thing], list[Thing], list[tuple[Cell, Food]]]:
    """Return what's in view: the things that stay put, the enemies, and the food, by cell."""
    still: list[Thing] = []
    enemies: list[Thing] = []
    food: list[tuple[Cell, Food]] = []
    for chunk in game.world.made_over(game.view, COLUMNS, ROWS):
        for cell, thing in chunk.things.items():
            if in_view(game.view, cell):
                (enemies if thing.kind.enemy else still).append(thing)
        food.extend(item for item in chunk.food.items() if in_view(game.view, item[0]))
    return (
        sorted(still, key=_by_cell),
        sorted(enemies, key=_by_cell),
        sorted(food, key=lambda item: item[0]),
    )


def _by_cell(thing: Thing) -> Cell:
    return thing.cell


def _runs_in_view(game: Expedition) -> list[list[Cell]]:
    """Return the body's cells in view, tail first, in unbroken runs (a trail joins each)."""
    runs: list[list[Cell]] = []
    run: list[Cell] = []
    for cell in reversed(game.body):
        if in_view(game.view, cell):
            run.append(cell)
        elif run:
            runs.append(run)
            run = []
    if run:
        runs.append(run)
    return runs


def _place(game: Expedition, cell: Cell) -> tuple[int, int]:
    """Return where ``cell``'s top left corner is drawn."""
    return cell[0] - game.view[0], TOP + cell[1] - game.view[1]


def _header(sketch: Sketch, game: Expedition) -> None:
    ring, furthest, length = header_text(game)
    size = sketch.points(0.55)
    sketch.text(COLUMNS * 0.12, TOP / 2, ring, points=size, bold=True)
    sketch.text(COLUMNS * 0.5, TOP / 2, furthest, points=size)
    sketch.text(COLUMNS * 0.88, TOP / 2, length, points=size, bold=True)


def _thing(sketch: Sketch, thing: Thing, place: tuple[int, int]) -> None:
    colours = sketch.colours
    x, y = place
    kind = thing.kind
    if kind is Kind.VINES:
        sketch.line(XY(x + 0.15, y + 0.15), XY(x + 0.85, y + 0.85), colour=colours.muted)
        sketch.line(XY(x + 0.85, y + 0.15), XY(x + 0.15, y + 0.85), colour=colours.muted)
        sketch.circle(Vec(x + 0.5, y + 0.5), 0.25, line=colours.muted)
        return
    if kind is Kind.BRAMBLE:
        sketch.circle(Vec(x + 0.5, y + 0.6), 0.22, fill=colours.muted)
        return
    if kind is Kind.KEY:
        sketch.circle(Vec(x + 0.32, y + 0.5), 0.16, line=colours.amber)
        sketch.line(XY(x + 0.48, y + 0.5), XY(x + 0.85, y + 0.5), colour=colours.amber)
        sketch.line(XY(x + 0.75, y + 0.5), XY(x + 0.75, y + 0.68), colour=colours.amber)
        return
    if kind is Kind.CHEST:
        sketch.box(x + GAP, y + 0.2, 1 - 2 * GAP, 0.65, fill=colours.amber, radius=0.08)
        sketch.box(x + GAP, y + 0.2, 1 - 2 * GAP, 0.22, fill=colours.purple, radius=0.08)
        sketch.box(x + 0.43, y + 0.38, 0.14, 0.16, fill=colours.text)
        return
    if kind.enemy:
        _enemy(sketch, thing, place, colours)
        return
    fill = {
        Kind.BOULDER: colours.muted,
        Kind.CACHE: colours.purple if thing.treasure else colours.amber,
        Kind.GATE: colours.red,
    }[kind]
    sketch.box(x + GAP, y + GAP, 1 - 2 * GAP, 1 - 2 * GAP, fill=fill, radius=0.1)
    if kind is Kind.CACHE:
        _pips(sketch, thing, place, colours.text)
    if kind is Kind.GATE:  # a keyhole
        sketch.circle(Vec(x + 0.5, y + 0.42), 0.1, fill=colours.bg)
        sketch.box(x + 0.46, y + 0.45, 0.08, 0.2, fill=colours.bg)


def _food(sketch: Sketch, food: Food, place: tuple[int, int], look: Look) -> None:
    """Draw ``food`` in the cell at ``place``: each pickup a shape and colour of its own."""
    colours = sketch.colours
    x, y = place
    centre = Vec(x + 0.5, y + 0.5)
    if food is Food.RATION:
        draw_ration(sketch, place, look.rations)
    elif food is Food.FEAST:
        sketch.circle(centre, FIGURE, fill=colours.amber, line=colours.text)
    elif food is Food.BERRIES:
        for dx, dy in ((0.35, 0.4), (0.65, 0.4), (0.5, 0.65)):
            sketch.circle(Vec(x + dx, y + dy), 0.14, fill=colours.purple)
    elif food is Food.TONIC:  # a flask, stoppered
        sketch.box(x + 0.35, y + 0.25, 0.3, 0.6, fill=colours.red, radius=0.15)
        sketch.line(XY(x + 0.5, y + 0.25), XY(x + 0.62, y + 0.1), colour=colours.green)
    elif food is Food.SHIELD:  # a buckler
        sketch.box(
            x + 0.25, y + 0.25, 0.5, 0.55, fill=colours.muted, line=colours.text, radius=0.12
        )
    else:  # a trinket: a shiny coin with a hole
        sketch.circle(centre, 0.3, fill=colours.amber, line=colours.text)
        sketch.circle(centre, 0.08, fill=colours.bg)


def _enemy(sketch: Sketch, thing: Thing, place: tuple[int, int], colours: Palette) -> None:
    fill = {
        Kind.WOLF: colours.faint,
        Kind.BEETLE: colours.green,
        Kind.CROW: colours.purple,
        Kind.GOBLIN: colours.amber,
        Kind.TROLL: colours.text,
    }[thing.kind]
    centre = Vec(place[0] + 0.5, place[1] + 0.5)
    sketch.circle(centre, 0.42, fill=fill, line=colours.red if thing.resting else None)
    sketch.text(
        centre.x, centre.y, LETTERS[thing.kind], colour=colours.bg, points=sketch.points(0.6)
    )
    _pips(sketch, thing, place, colours.text)


def _pips(sketch: Sketch, thing: Thing, place: tuple[int, int], colour: str) -> None:
    """Draw a dot under ``thing`` for each point of health it has, when it has more than 1."""
    health = thing.health or 0
    if health < 2:
        return
    x, y = place
    shown = min(health, 5)
    for index in range(shown):
        across = x + 0.5 + (index - (shown - 1) / 2) * 0.18
        sketch.circle(Vec(across, y + 0.9), PIP, fill=colour)


def _party(sketch: Sketch, game: Expedition, look: Look) -> None:
    colours = sketch.colours
    runs = _runs_in_view(game)
    for run in runs:
        for cell in run:
            if cell != game.head:
                draw_adventurer(sketch, _place(game, cell), look)
    hx, hy = _place(game, game.head)
    draw_adventurer(sketch, (hx, hy), look, leader=True)
    leader = Vec(hx + 0.5, hy + 0.5)
    if look.trail is not None:
        for run in runs:
            view_x, view_y = game.view
            draw_trail(sketch, [(x - view_x, y - view_y) for x, y in run], TOP, look.trail)
    if game.stalled and game.bumped is not None:
        if in_view(game.view, game.bumped):
            bx, by = _place(game, game.bumped)
            sketch.box(bx, by, 1, 1, line=colours.red)
        sketch.circle(leader, FIGURE, line=colours.amber)
    if game.crash is not None:
        if game.crash.into == "self":
            x, y = _place(game, game.crash.cell)
            sketch.circle(Vec(x + 0.5, y + 0.5), 0.3, line=look.fall)
        sketch.circle(leader, FIGURE, line=look.fall)

"""Classic drawn: the party on a walled field, a ration to reach (no art yet), in its outfit."""

from __future__ import annotations

from arcadekit.vector import Vec
from sketchkit.sketch import Sketch

from expeditions.classic import COLUMNS, ROWS, Snake
from expeditions.drawing.look import FIGURE, draw_adventurer, draw_ration, draw_trail, look_of


def draw(sketch: Sketch, game: Snake) -> None:
    """Draw the field, the ration and the party (the leader ringed; marked where it fell)."""
    look = look_of(game.outfit, sketch.colours)
    sketch.frame(0, 0, COLUMNS, ROWS)
    for row in range(ROWS):
        for column in range(row % 2, COLUMNS, 2):  # a faint chequer to count cells by
            sketch.box(column, row, 1, 1, fill=look.ground)
    if game.ration is not None:
        draw_ration(sketch, game.ration, look.rations)
    for index, cell in enumerate(reversed(game.body)):
        draw_adventurer(sketch, cell, look, leader=index == len(game.body) - 1)
    if look.trail is not None:
        draw_trail(sketch, game.body, 0, look.trail)
    if game.crash is not None:
        if game.crash.into == "self":  # mark where the leader walked into the party
            x, y = game.crash.cell
            sketch.circle(Vec(x + 0.5, y + 0.5), 0.3, line=look.fall)
        hx, hy = game.head
        sketch.circle(Vec(hx + 0.5, hy + 0.5), FIGURE, line=look.fall)
    if game.won:
        sketch.text(COLUMNS / 2, ROWS / 2 - 2, "Every cell filled!", points=16, bold=True)

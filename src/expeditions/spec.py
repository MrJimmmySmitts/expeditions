"""The expeditions as arcadeshell's screens show them: :data:`SPEC` (no toolkit).

One :class:`~arcadeshell.spec.GameSpec` for the desktop and the phone: the two
modes, the drawing, the keys and the arrows under the field, and how to play.
An app that brings the game into its own (with its own key, name, level or
prizes) makes a copy with :func:`dataclasses.replace`.
"""

from __future__ import annotations

from arcadeshell.spec import GameSpec

from expeditions.drawing.wild import draw_game
from expeditions.modes import MODES, make

CONTROLS = (
    "Arrow keys or WASD lead the party. In Explore, running into something costs an"
    " adventurer: turn away, or keep going to bash it. A tonic, shield or trinket helps for"
    " a few seconds. Keys open locked gates and chests"
)
"""How to play, on the desktop."""
TOUCH_HELP = (
    "Tap the arrows under the field to lead the party.",
    "Tap the field, or an arrow, to set off.",
    "Explore: the wilderness has no edge, and gets harder each ring further out. The party"
    " is your health: running into something costs the adventurer at the back; turn away,"
    " or keep going to bash it. Rations don't grow back, so keep moving.",
    "Pickups last a few seconds: a battle tonic makes bumps free and the party hit harder, a"
    " shield blocks the next blows, and a trinket keeps goblins and crows busy.",
    "Landmarks further out hide a chest: find the keys to open their gates and the chest.",
    "Classic: pick up rations to grow the party, and don't hit the walls or yourselves. It"
    " speeds up as it grows.",
    "Once it's over, tap the field to set out again.",
    "Expeditions raise the party's level, which makes it stronger.",
)
"""How to play, on the phone."""

SPEC = GameSpec(
    key="expeditions",
    name="Expeditions",
    make=make,
    draw=draw_game,
    icon="🧭",
    ready="Press an arrow key to set off",
    variants=MODES,
    controls=CONTROLS,
    touch_help=TOUCH_HELP,
    touch_ready="Tap, or an arrow, to set off",
    taps=True,
    pad=True,
    restarts=True,
    new_label="Reset",
)
"""The expeditions, Explore first."""

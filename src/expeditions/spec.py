"""Expeditions as arcadeshell's screens show it: :data:`SPEC` (no toolkit).

One for the desktop and the phone: its two modes, the drawing, and how to play; the keys and the
arrows under the field are the engine's for any trek. An app that brings the game into its own
(with its own key, name, level or prizes) makes a copy with :func:`dataclasses.replace`.
"""

from __future__ import annotations

from alloengine.trek import trek_spec

from expeditions.drawing import draw
from expeditions.modes import MODES, make

CONTROLS = (
    "Arrow keys or WASD lead the party. In Explore, running into something costs an"
    " adventurer: turn away, or keep going to bash it. A tonic, shield or trinket helps for"
    " a few seconds. Keys open locked gates and chests. Further out, bubbles in the marsh mean"
    " something's lying low"
)
"""How to play, on the desktop."""
TOUCH_HELP = (
    "Tap the arrows under the field to lead the party.",
    "Tap the field, or an arrow, to set off.",
    "Explore: the wilderness has no edge, and gets harder each ring further out. The party"
    " is your health: running into something costs the adventurer at the back; turn away,"
    " or keep going to bash it. Rations don't grow back, so keep moving.",
    "Pickups last a few seconds: a battle tonic makes bumps free and the party hit harder, a"
    " shield blocks the next blows, and a trinket keeps goblins, crows and lurkers busy.",
    "From ring 4 there's marsh: go round its pools, push through its reeds (they slow the party),"
    " and keep clear of bubbles, where a bog lurker lies low until someone comes close.",
    "Landmarks further out hide a chest: find the keys to open their gates and the chest.",
    "Classic: pick up rations to grow the party, and don't hit the walls or yourselves. It"
    " speeds up as it grows.",
    "Once it's over, tap the field to set out again.",
    "Expeditions raise the party's level, which makes it stronger.",
)
"""How to play, on the phone."""

SPEC = trek_spec(
    "expeditions",
    "Expeditions",
    make,
    draw,
    icon="🧭",
    variants=MODES,
    controls=CONTROLS,
    touch_help=TOUCH_HELP,
    new_label="Reset",
)
"""The expeditions, Explore first."""

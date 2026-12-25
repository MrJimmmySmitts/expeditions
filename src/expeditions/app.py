"""Expeditions as an app of its own: arcadeshell's :class:`~arcadeshell.app.App`.

The window and the phone's screen are arcadeshell's: this says what's particular to the game
in them, over the save its :class:`~expeditions.keeper.Keeper` keeps.
"""

from __future__ import annotations

from arcadeshell.app import App

from expeditions.keeper import Keeper
from expeditions.palette import DARK, LIGHT
from expeditions.save import NAME, save_dir
from expeditions.spec import SPEC
from expeditions.words import party_text, record_lines

APP: App[Keeper] = App(
    title="Expeditions",
    name="expeditions",
    spec=SPEC,
    light=LIGHT,
    dark=DARK,
    make_host=Keeper,
    save_path=lambda: save_dir() / NAME,
    level_text=lambda keeper: party_text(keeper.progress),
    record_lines=lambda keeper: record_lines(keeper.save),
    records_tip="Your best scores, and how far the party has been",
)
"""Expeditions, standing alone on the desktop and the phone."""

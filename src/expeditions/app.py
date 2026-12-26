"""Expeditions as an app of its own: :data:`APP`, for the window and the phone's screen."""

from __future__ import annotations

from dataclasses import replace

from alloengine.alone import alone

from expeditions.palette import DARK, LIGHT
from expeditions.progress import PROGRESSION
from expeditions.spec import SPEC

APP = replace(
    alone(SPEC, LIGHT, DARK, progression=PROGRESSION),
    records_tip="Your best scores, and how far the party has been",
)

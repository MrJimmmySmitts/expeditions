"""What the party picks up, and what each gives.

Rations, berries and feasts recruit. The rest help for a few seconds, never for the whole run, so
the level stays the only lasting strength.
"""

from __future__ import annotations

from trekkit.pickups import Pickup

RATION = Pickup("a", "Ration", worth=1, grows=1, shared=True)
BERRIES = Pickup("u", "Berries", grows=1)
FEAST = Pickup("g", "Feast", worth=5, grows=3, shared=True)
TONIC = Pickup("p", "Battle tonic", worth=1, seconds=8, hits=2, braces=True)
SHIELD = Pickup("o", "Shield", worth=1, seconds=12, blocks=3)
TRINKET = Pickup("z", "Trinket", worth=1, seconds=10, calms=True)

PICKUPS = (RATION, BERRIES, FEAST, TONIC, SHIELD, TRINKET)
"""Every pickup."""

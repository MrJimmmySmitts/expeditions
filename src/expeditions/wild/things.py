"""The cast: the obstacles and the enemies in the wilderness."""

from __future__ import annotations

from trekkit.things import Kind, Leaves
from trekkit.walks import Chase, Forage, Lurk, Patrol, Plod, Wander

from expeditions.wild.pickups import FEAST, RATION

CACHE = Kind("c", "Supply cache", 2, leaves=Leaves(RATION, 1 / 3))
TREASURE = Kind("T", "Treasure cache", 3, toughness=2, worth=10, leaves=Leaves(RATION))
BOULDER = Kind("#", "Boulder")
BRAMBLE = Kind(".", "Bramble", 1, worth=2)
GATE = Kind("D", "Locked gate", locked=True)
CHEST = Kind("C", "Chest", locked=True, worth=20, leaves=Leaves(FEAST))
VINES = Kind("~", "Vines", solid=False, slows=4)
POOL = Kind("=", "Pool")
REEDS = Kind(",", "Reeds", solid=False, slows=2)
KEY = Kind("k", "Key", solid=False, keys=1)
WOLF = Kind("b", "Wolf pup", 1, worth=1, walk=Wander, every=45)
BEETLE = Kind("e", "Giant beetle", 3, worth=3, walk=Plod, every=30)
CROW = Kind("m", "Crow", 1, worth=1, walk=Forage, every=24)
GOBLIN = Kind("r", "Goblin thief", 2, worth=2, walk=Chase, every=36)
TROLL = Kind("V", "Troll", 10, worth=10, walk=Patrol, every=42)
LURKER = Kind("l", "Bog lurker", 3, worth=3, walk=Lurk, every=18)

OBSTACLES = (CACHE, TREASURE, BOULDER, BRAMBLE, GATE, CHEST, VINES, KEY, POOL, REEDS)
ENEMIES = (WOLF, BEETLE, CROW, GOBLIN, TROLL, LURKER)
KINDS = (*OBSTACLES, *ENEMIES)
"""Everything there is, obstacles first."""

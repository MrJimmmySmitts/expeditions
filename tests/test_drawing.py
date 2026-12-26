"""How each mode looks: what stands for what, the words round it, and what's worn."""

from __future__ import annotations

import unittest
from typing import cast

from arcadekit.core import Control
from sketches import Recorder
from sketchkit.palette import Palette, mix
from sketchkit.sketch import Sketch
from trekkit.filing import FileGame
from trekkit.pickups import Pickup, have
from trekkit.things import Kind, Thing
from trekkit.worn import Worn
from worlds import MIRE, play, steps, tap

from expeditions.drawing import EXPLORE_LOOK, draw
from expeditions.modes import CLASSIC, EXPLORE, make
from expeditions.palette import DARK, LIGHT
from expeditions.party import Party, for_level
from expeditions.wild.expedition import Expedition
from expeditions.wild.land import SIZE
from expeditions.wild.pickups import PICKUPS, SHIELD, TONIC
from expeditions.wild.things import CACHE, CHEST, ENEMIES, GATE, KEY, KINDS, LURKER, TREASURE

WORN = Worn("#d4a017", "#4a5568", "#5b8c3a", "#7d3c98", "#c9a66b", "#e0592a")

TINT = mix(LIGHT.field, LIGHT.amber, 0.16)


def drawn(game: FileGame, colours: Palette = LIGHT) -> Recorder:
    """Return a sketch with ``game`` drawn on it."""
    sketch = Recorder(colours)
    draw(cast(Sketch, sketch), game)  # type: ignore[arg-type]
    return sketch


def marks(what: Kind | Pickup) -> str:
    """Return what's drawn for ``what`` alone."""
    empty, game = play("    S"), play("    S")
    cell = (game.window.corner[0] + 2, game.window.corner[1] + 2)
    if isinstance(what, Kind):
        game.ground.put(Thing(what, cell))
    else:
        game.ground.leave(cell, what)
    before = drawn(empty).marks
    return repr([mark for mark in drawn(game).marks if mark not in before])


class LookTests(unittest.TestCase):
    def test_everything_looks_like_itself(self) -> None:
        looks = [marks(what) for what in (*KINDS, *PICKUPS)]
        self.assertNotIn("[]", looks)
        self.assertEqual(len(set(looks)), len(looks))

    def test_each_enemy_has_a_letter_of_its_own(self) -> None:
        letters = [EXPLORE_LOOK.sign(enemy).letter for enemy in ENEMIES]
        self.assertEqual(letters, ["w", "B", "c", "g", "T", "L"])
        shapes = [EXPLORE_LOOK.sign(lock).shape for lock in (KEY, GATE, CHEST)]
        self.assertEqual(len(set(shapes)), 3)

    def test_treasure_is_told_from_a_plain_cache_by_its_colour(self) -> None:
        signs = [EXPLORE_LOOK.sign(cache) for cache in (CACHE, TREASURE)]
        self.assertEqual([sign.colour for sign in signs], ["amber", "purple"])

    def test_the_field_leaves_a_line_above_and_below(self) -> None:
        self.assertEqual(drawn(play("    S")).named("frame"), [(0, 1, 24, 16)])

    def test_the_marsh_is_tinted_and_named_and_its_lurkers_are_bubbles(self) -> None:
        game = Expedition(1, maker=MIRE.area)
        steps(game, 1)
        plain = drawn(play("    S"))
        self.assertNotIn(TINT, {how.get("fill") for how in plain.how("box")})
        self.assertIn(TINT, {how.get("fill") for how in drawn(game).how("box")})
        game.line.cells[0] = (SIZE, 8)
        self.assertEqual(drawn(game).words()[0], "Ring 1 · Marsh")
        lurker = play("    S", speed=1000)
        lurker.ground.put(Thing(LURKER, (12, 12)))
        self.assertNotIn("L", drawn(lurker).words())
        steps(lurker, LURKER.every)
        self.assertNotIn("L", drawn(lurker).words(), "no one's near")
        lurker.ground.put(Thing(LURKER, (6, 10)))
        steps(lurker, LURKER.every)
        self.assertIn("L", drawn(lurker).words())

    def test_both_modes_draw_in_both_themes_and_in_whats_worn(self) -> None:
        for mode in (EXPLORE, CLASSIC):
            for colours in (LIGHT, DARK):
                game = make(1, mode, Party(1, WORN))
                tap(game, Control.RIGHT)
                sketch = drawn(game, colours)
                used = {how.get("fill") for how in sketch.how("circle") + sketch.how("box")}
                self.assertLessEqual({WORN.party, WORN.leader, WORN.food}, used, mode)
                self.assertIn(WORN.trail, {how.get("colour") for how in sketch.how("line")})

    def test_where_it_ended_is_marked(self) -> None:
        game = make(1, CLASSIC, Party(1, WORN))
        tap(game, Control.UP)
        steps(game, 1000)
        self.assertTrue(game.over)
        self.assertIn(WORN.fall, {how.get("line") for how in drawn(game).how("circle")})


class WordsTests(unittest.TestCase):
    def test_above_are_the_ring_the_keys_and_the_party(self) -> None:
        game = play("    S")
        self.assertEqual(drawn(game).words()[:3], ["Ring 0", "Furthest ring 0", "Party 6"])
        game.furthest, game.keys = 3, 2
        self.assertIn("Furthest ring 3 · 2 keys", drawn(game).words())

    def test_below_is_what_the_level_gives_or_whats_been_had(self) -> None:
        game = play("    S", for_level(3))
        summary = "Level 3: Might +1 · Armour +1"
        self.assertIn(summary, drawn(game).words())
        have(game.had, TONIC)
        have(game.had, SHIELD)
        self.assertIn("Battle tonic 8s · Shield 12s, 3 blocks", drawn(game).words())
        self.assertNotIn(summary, drawn(game).words())


if __name__ == "__main__":
    unittest.main()

"""Tests for the game on screen: the wilderness and the classic drawn, the look, the modes."""

from __future__ import annotations

import os
import sys
import unittest
from pathlib import Path
from typing import Any

os.environ.setdefault("NUMBERGOUP_SILENT", "1")  # never play sounds while testing
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from arcadekit.core import Control
from worlds import EMPTY, Recorder, camp, maps, play, put, steps

from expeditions.classic import Snake
from expeditions.drawing.look import FIGURE, RATION, look_of
from expeditions.drawing.wild import draw, draw_game, footer_text, header_text
from expeditions.modes import CLASSIC, EXPLORE, MODES, boxes_earned, make
from expeditions.outfit import Outfit
from expeditions.palette import DARK, LIGHT
from expeditions.party import Party
from expeditions.spec import SPEC
from expeditions.stats import for_level
from expeditions.wild.chunks import CAMP_KEY
from expeditions.wild.expedition import TOP, Expedition
from expeditions.wild.pickups import Food
from expeditions.wild.things import Kind, Thing, treasure_cache

RED_OR_AMBER = (LIGHT.red, LIGHT.amber)


def everything() -> Expedition:
    """Return a run with one of everything in view, the party set off."""
    game = Expedition(1, maker=maps({CAMP_KEY: camp("    S  a")}))
    left, top = game.view
    cells = iter((left + x, top + y) for y in (2, 6) for x in range(0, 24, 2))
    put(game, *[Thing(kind, next(cells)) for kind in Kind], treasure_cache(next(cells)))
    for x, food in enumerate(Food):
        game.add_food((left + 2 * x, top + 4), food)
    game.press(Control.RIGHT)
    return game


class DrawingTests(unittest.TestCase):
    def test_everything_draws_in_both_themes(self) -> None:
        for colours in (LIGHT, DARK):
            sketch = Recorder(colours)
            draw(sketch, everything())  # type: ignore[arg-type]
            self.assertEqual(sketch.named("frame"), [(0, TOP, 24, 16)])
            letters = set(sketch.words())
            self.assertTrue({"w", "B", "c", "g", "T"} <= letters, "a letter on each enemy")
            self.assertIn("Ring 0", letters)
            self.assertIn(Expedition(1).stats.summary, letters, "under the view")

    def test_each_pickup_has_a_shape_of_its_own(self) -> None:
        def marks(food: Food) -> list[str]:
            game = Expedition(1, maker=maps({CAMP_KEY: camp("    S")}))
            game.add_food((game.view[0], game.view[1] + 2), food)
            plain, sketch = Recorder(), Recorder()
            draw(plain, Expedition(1, maker=maps({CAMP_KEY: camp("    S")})))  # type: ignore[arg-type]
            draw(sketch, game)  # type: ignore[arg-type]
            return [repr(mark) for mark in sketch.marks if mark not in plain.marks]

        shapes = [marks(food) for food in Food]
        self.assertTrue(all(shapes), "every pickup is drawn")
        self.assertEqual(len({tuple(shape) for shape in shapes}), len(Food), "and differently")

    def test_the_line_under_shows_the_effects_and_their_seconds(self) -> None:
        game = everything()
        self.assertEqual(footer_text(game), game.stats.summary, "the level's stats with none on")
        game.effects.start(Food.TONIC)
        game.effects.start(Food.SHIELD)
        self.assertEqual(footer_text(game), "Battle tonic 8s · Shield 12s, 3 blocks")
        for _ in range(121):
            game.effects.tick()
        self.assertEqual(footer_text(game), "Battle tonic 7s · Shield 11s, 3 blocks", "rounded up")
        sketch = Recorder()
        draw(sketch, game)  # type: ignore[arg-type]
        self.assertIn(footer_text(game), sketch.words())

    def test_the_line_above_says_the_ring_and_the_party(self) -> None:
        game = everything()
        self.assertEqual(header_text(game), ("Ring 0", "Furthest ring 0", "Party 6"))
        game.furthest = 3
        self.assertEqual(header_text(game)[1], "Furthest ring 3")

    def test_only_what_is_in_view_is_drawn_where_it_falls(self) -> None:
        game = Expedition(1, maker=maps({CAMP_KEY: camp("    S a"), (3, 0): ("a", *EMPTY[1:])}))
        game.world.chunk((3, 0))
        sketch = Recorder()
        draw(sketch, game)  # type: ignore[arg-type]
        left, top = game.view
        ration = (6 - left + 0.5 - RATION, TOP + 8 - top + 0.5 - RATION)
        rations = [args for args in sketch.named("box") if (args[0], args[1]) == ration]
        self.assertTrue(rations, "the camp's ration, placed by the view")
        far = [args for args in sketch.named("circle") if args[0].x > 24]
        self.assertFalse(far, "the far chunk's ration isn't drawn")
        boxes = sketch.named("box")
        self.assertTrue(all(-1 < args[0] < 24 for args in boxes), "nothing off the view")

    def test_a_moving_view_moves_the_things_not_the_chequer(self) -> None:
        game = everything()

        def drawn() -> tuple[list[Any], list[Any]]:
            sketch = Recorder()
            draw(sketch, game)  # type: ignore[arg-type]
            boxes = sketch.named("box")
            return [b for b in boxes if b[2] == 1], [b for b in boxes if b[2] < 1]

        chequer, things = drawn()
        game.view = (game.view[0] + 1, game.view[1])
        chequer_after, things_after = drawn()
        self.assertEqual(chequer_after, chequer)
        self.assertNotEqual(things_after, things)

    def test_an_enemy_moving_leaves_the_order_of_the_rest(self) -> None:
        game = everything()

        def shapes() -> list[Any]:
            sketch = Recorder()
            draw(sketch, game)  # type: ignore[arg-type]
            return sketch.marks

        before = shapes()
        wolf = next(t for t in game.enemies if t.kind is Kind.WOLF)
        game.relocate(wolf, (wolf.cell[0], wolf.cell[1] + 1))
        after = shapes()
        changed = [i for i, (a, b) in enumerate(zip(before, after, strict=True)) if a != b]
        enemies_from = next(i for i, mark in enumerate(before) if mark[0] == "circle")
        self.assertTrue(changed)
        self.assertTrue(all(i >= enemies_from for i in changed), "only what's drawn after it")

    def test_a_party_partly_out_of_view_is_drawn_in_runs(self) -> None:
        game = play("    S", speed=4)
        steps(game, 4 * 20)
        game.view = (game.head[0] - 3, game.view[1])  # two of its six cells off the left
        sketch = Recorder()
        draw(sketch, game)  # type: ignore[arg-type]
        body = [args for args in sketch.named("circle") if args[1] == FIGURE]
        self.assertEqual(len(body), 4, "the leader and the three behind them in view")
        self.assertTrue(all(args[0].x >= 0 for args in body))

    def test_a_stall_and_a_crash_are_marked(self) -> None:
        stalled = play("    S#")
        steps(stalled, stalled.steps_per_move)
        self.assertTrue(stalled.stalled)
        sketch = Recorder()
        draw(sketch, stalled)  # type: ignore[arg-type]
        outlined = [name for name, _, kw in sketch.marks if kw.get("line") in RED_OR_AMBER]
        self.assertEqual(outlined, ["box", "circle"], "the thing it's stalled on, and the leader")
        spent = everything()
        spent.lose_cell()
        while not spent.over:
            spent.lose_cell()
        sketch = Recorder()
        draw(sketch, spent)  # type: ignore[arg-type]
        self.assertTrue(any(kw.get("line") == LIGHT.red for _, _, kw in sketch.marks))

    def test_either_variant_draws(self) -> None:
        for game, top in ((Snake(1), 0), (Expedition(1), TOP)):
            sketch = Recorder()
            draw_game(sketch, game)  # type: ignore[arg-type]
            self.assertEqual(sketch.named("frame")[0][1], top)


GOLD, SLATE, MOSS, PLUM, SAND, EMBER = (
    "#d4a017",
    "#4a5568",
    "#5b8c3a",
    "#7d3c98",
    "#c9a66b",
    "#e0592a",
)
WORN = Outfit(party=GOLD, leader=SLATE, rations=MOSS, ground=PLUM, trail=SAND, fall=EMBER)


class LookTests(unittest.TestCase):
    def test_what_is_worn_takes_the_place_of_the_theme(self) -> None:
        plain = look_of(Outfit(), LIGHT)
        self.assertEqual(plain.leader, LIGHT.primary)
        self.assertEqual(plain.rations, LIGHT.red)
        self.assertIsNone(plain.trail)
        look = look_of(Outfit(party=GOLD, ground=SLATE), DARK)
        self.assertEqual(look.party, GOLD)
        self.assertNotIn(look.ground, (plain.ground, SLATE), "softened")

    def test_both_modes_draw_in_the_outfit(self) -> None:
        for game in (Snake(1), everything()):
            with self.subTest(type(game).__name__):
                game.outfit = WORN
                sketch = Recorder()
                draw_game(sketch, game)  # type: ignore[arg-type]
                used = {
                    value
                    for _, args, kwargs in sketch.marks
                    for value in (*args, *kwargs.values())
                    if isinstance(value, str)
                }
                self.assertTrue({GOLD, SLATE, MOSS, SAND} <= used)
                trail = [kw for name, _, kw in sketch.marks if name == "line"]
                self.assertTrue(any(kw.get("colour") == SAND for kw in trail))

    def test_where_the_classic_ended_is_marked(self) -> None:
        game = Snake(1)
        game.outfit = WORN
        game.press(Control.UP)
        while not game.over:
            game.step()
        sketch = Recorder()
        draw_game(sketch, game)  # type: ignore[arg-type]
        self.assertTrue(any(kw.get("line") == EMBER for _, _, kw in sketch.marks))


class ModeTests(unittest.TestCase):
    def test_explore_first_then_the_classic(self) -> None:
        self.assertEqual(MODES, ((EXPLORE, "Explore"), (CLASSIC, "Classic")))
        self.assertEqual(SPEC.variants, MODES)
        self.assertIsInstance(make(1, EXPLORE), Expedition)
        self.assertIsInstance(make(1, "anything else"), Expedition)
        made = make(1, EXPLORE, Party(4, WORN))
        assert isinstance(made, Expedition)
        self.assertEqual(made.stats, for_level(4), "the level gives the party its stats")
        self.assertEqual(made.outfit, WORN, "dressed in the outfit")
        classic = make(1, CLASSIC, Party(4, WORN))
        self.assertIsInstance(classic, Snake)
        self.assertEqual(classic.outfit, WORN)

    def test_a_box_for_each_new_ring_reached(self) -> None:
        game = make(1, EXPLORE)
        assert isinstance(game, Expedition)
        self.assertEqual(boxes_earned(game), 0)
        game.furthest = 3
        self.assertEqual(boxes_earned(game), 3)
        self.assertEqual(boxes_earned(make(1, CLASSIC)), 0, "Classic earns none")


if __name__ == "__main__":
    unittest.main()

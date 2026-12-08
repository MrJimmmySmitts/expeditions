"""Tests for the open world's pickups: what each gives, how long, and where they're found."""

from __future__ import annotations

import os
import random
import sys
import unittest
from pathlib import Path

os.environ.setdefault("NUMBERGOUP_SILENT", "1")  # never play sounds while testing
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from arcadekit.core import STEPS_A_SECOND, Control
from worlds import START_ROW, play, put, steps, tap

from expeditions.wild.chunks import TREATS, generate
from expeditions.wild.effects import Effects
from expeditions.wild.expedition import START_LENGTH
from expeditions.wild.maps import read_map
from expeditions.wild.pickups import SHIELD_BLOCKS, Food
from expeditions.wild.things import Kind, Thing


class FoodTests(unittest.TestCase):
    def test_each_has_its_own_character(self) -> None:
        chars = [food.char for food in Food]
        self.assertEqual(len(set(chars)), len(chars))
        self.assertFalse(set(chars) & ({kind.char for kind in Kind} | {"S", "T", " "}))
        self.assertIs(Food.from_char("p"), Food.TONIC)
        self.assertIsNone(Food.from_char("!"))

    def test_renown_adds_to_rations_only(self) -> None:
        self.assertEqual(Food.RATION.growth(1), 2)
        self.assertEqual(Food.FEAST.growth(1), 4)
        self.assertEqual(Food.BERRIES.growth(1), 1)
        self.assertEqual(Food.TONIC.growth(1), 0)

    def test_only_the_three_treats_are_timed(self) -> None:
        timed = {food for food in Food if food.timed}
        self.assertEqual(timed, {Food.TONIC, Food.SHIELD, Food.TRINKET})


class EffectsTests(unittest.TestCase):
    def test_an_effect_counts_down_and_ends(self) -> None:
        effects = Effects()
        effects.start(Food.RATION)
        self.assertFalse(effects.left, "feeding gives no effect")
        effects.start(Food.TRINKET)
        for _ in range(Food.TRINKET.steps - 1):
            effects.tick()
        self.assertEqual(effects.shown(), [(Food.TRINKET, 1)])
        effects.tick()
        self.assertFalse(effects.on(Food.TRINKET))
        self.assertEqual(effects.shown(), [])

    def test_eating_again_starts_it_afresh(self) -> None:
        effects = Effects()
        effects.start(Food.TONIC)
        for _ in range(STEPS_A_SECOND * 5):
            effects.tick()
        effects.start(Food.TONIC)
        self.assertEqual(effects.left[Food.TONIC], Food.TONIC.steps)

    def test_a_shield_ends_when_its_blocks_are_used(self) -> None:
        effects = Effects()
        self.assertFalse(effects.block(), "nothing to block with")
        effects.start(Food.SHIELD)
        for _ in range(SHIELD_BLOCKS):
            self.assertTrue(effects.block())
        self.assertFalse(effects.on(Food.SHIELD))
        self.assertFalse(effects.block())

    def test_a_shield_run_out_of_time_blocks_nothing(self) -> None:
        effects = Effects()
        effects.start(Food.SHIELD)
        for _ in range(Food.SHIELD.steps):
            effects.tick()
        self.assertEqual(effects.blocks, 0)
        self.assertFalse(effects.block())


class EatingTests(unittest.TestCase):
    def test_each_feeds_and_scores_its_own(self) -> None:
        for food, points, growth in (
            (Food.RATION, 1, 1),
            (Food.BERRIES, 0, 1),
            (Food.FEAST, 5, 3),
            (Food.TONIC, 1, 0),
        ):
            game = play(f"    S{food.char}")
            steps(game, game.steps_per_move)
            self.assertEqual((game.score, game.length), (points, START_LENGTH + growth), food)
            self.assertFalse(game.has_food((5, START_ROW)))

    def test_a_treat_starts_its_timer_and_the_timer_runs_out(self) -> None:
        game = play("    Sz")
        steps(game, game.steps_per_move)
        self.assertTrue(game.effects.on(Food.TRINKET))
        steps(game, Food.TRINKET.steps)
        self.assertFalse(game.effects.on(Food.TRINKET))

    def test_a_tonic_makes_bumps_free_and_bites_twice_as_hard(self) -> None:
        game = play("    Sp#c")
        steps(game, 2 * game.steps_per_move)  # eats the tonic, then bumps the boulder
        self.assertTrue(game.stalled)
        self.assertEqual(game.length, START_LENGTH, "the bump cost nothing")
        hot = play("    SpT")
        steps(hot, 2 * hot.steps_per_move)
        tap(hot, Control.RIGHT)
        steps(hot, 1)
        self.assertIsNone(hot.thing_at((6, START_ROW)), "a plain bite breaks treasure with it")

    def test_a_tonic_wears_off(self) -> None:
        game = play("    Sp", speed=1000)
        game.effects.start(Food.TONIC)
        steps(game, Food.TONIC.steps)
        self.assertFalse(game.effects.on(Food.TONIC))

    def test_a_shield_blocks_bumps_then_is_used_up(self) -> None:
        game = play("    So#")
        steps(game, 2 * game.steps_per_move)
        for _ in range(SHIELD_BLOCKS - 1):
            tap(game, Control.RIGHT)
            steps(game, 1)
        self.assertEqual(game.length, START_LENGTH, "three bumps blocked")
        self.assertFalse(game.effects.on(Food.SHIELD))
        tap(game, Control.RIGHT)
        steps(game, 1)
        self.assertEqual(game.length, START_LENGTH - 1, "the fourth costs a cell")

    def test_a_shield_blocks_a_bite(self) -> None:
        game = play(" r  S", speed=1000)
        game.effects.start(Food.SHIELD)
        steps(game, Kind.GOBLIN.steps)
        self.assertEqual(game.length, START_LENGTH)
        self.assertEqual(game.effects.blocks, SHIELD_BLOCKS - 1)
        self.assertGreater(game.enemies[0].rest, 0, "the goblin still turns away and rests")

    def test_a_trinket_keeps_goblins_and_crows_off(self) -> None:
        for trinket in (False, True):
            game = play(" r  S", speed=1000)
            if trinket:
                game.effects.start(Food.TRINKET)
            goblin = game.enemies[0]
            steps(game, Kind.GOBLIN.steps * 4)
            bitten = game.length < START_LENGTH
            self.assertEqual(bitten, not trinket, trinket)
            self.assertNotIn(goblin.cell, game.body)

    def test_a_trinket_leaves_the_others_be(self) -> None:
        game = play("    S", speed=1000)
        game.effects.start(Food.TRINKET)
        tail = game.body[-1]
        put(game, Thing(Kind.BEETLE, (tail[0] - 1, tail[1]), way=(1, 0)))
        steps(game, Kind.BEETLE.steps)
        self.assertEqual(
            game.length, START_LENGTH - 1, "a beetle walks on into the back of the party"
        )

    def test_a_crow_takes_a_pickup_as_it_would_a_ration(self) -> None:
        game = play("    S", speed=1000)
        put(game, Thing(Kind.CROW, (20, 2)))
        game.add_food((21, 2), Food.TONIC)
        steps(game, Kind.CROW.steps)
        self.assertFalse(game.has_food((21, 2)))


class SpreadTests(unittest.TestCase):
    @staticmethod
    def found(ring: int) -> list[Food]:
        eaten: list[Food] = []
        for seed in range(300):
            eaten += read_map(generate(ring, random.Random(seed)), (0, 0)).food.values()
        return eaten

    def test_each_treat_comes_in_at_its_ring(self) -> None:
        for food, first, _ in TREATS:
            self.assertNotIn(food, self.found(first - 1), food)
            self.assertIn(food, self.found(first), food)

    def test_berries_take_over_as_rations_run_short(self) -> None:
        near, far = self.found(1), self.found(8)
        self.assertGreater(far.count(Food.BERRIES), near.count(Food.BERRIES))
        self.assertLess(far.count(Food.RATION), near.count(Food.RATION))

    def test_treats_are_rare(self) -> None:
        far = self.found(8)
        for food, _, _ in TREATS:
            self.assertLess(far.count(food), far.count(Food.RATION), food)


if __name__ == "__main__":
    unittest.main()

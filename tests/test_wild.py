"""The wilderness: what's in it, where it's found, and an expedition out into it."""

from __future__ import annotations

import random
import unittest

from arcadekit.core import Control, Phase, replay
from trekkit.land import START
from trekkit.maps import read
from trekkit.pickups import Pickup, have
from trekkit.recipes import Recipe, made
from trekkit.things import Kind, Thing
from trekkit.trek import SPENT
from trekkit.walks import Chase, Forage, Lurk, Patrol, Plod, Wander
from worlds import EMPTY, MIRE, Steady, maps, play, steps, tap

from expeditions.modes import boxes_earned
from expeditions.party import for_level
from expeditions.wild.expedition import Expedition
from expeditions.wild.land import LAND, SIZE, WILDERNESS
from expeditions.wild.landmarks import LANDMARKS
from expeditions.wild.marsh import MARSH, SHRINE
from expeditions.wild.pickups import BERRIES, FEAST, PICKUPS, RATION, SHIELD, TONIC, TRINKET
from expeditions.wild.things import (
    BEETLE,
    BOULDER,
    BRAMBLE,
    CACHE,
    CHEST,
    CROW,
    ENEMIES,
    GATE,
    GOBLIN,
    KEY,
    KINDS,
    LURKER,
    POOL,
    REEDS,
    TREASURE,
    TROLL,
    VINES,
    WOLF,
)

RING = 200
"""Areas of a ring looked at, to say what's in it."""


def found(ring: int, recipe: Recipe = WILDERNESS) -> list[Kind | Pickup]:
    """Return everything in :data:`RING` areas of ``ring``, made to ``recipe``."""
    everything: list[Kind | Pickup] = []
    for seed in range(RING):
        area = read(made(recipe, SIZE, ring, random.Random(seed)), SIZE, LAND.legend)
        everything += [thing.kind for thing in area.things]
        everything += area.pickups.values()
    return everything


class CastTests(unittest.TestCase):
    def test_what_each_takes_and_is_worth(self) -> None:
        self.assertEqual(
            {kind: (kind.health, kind.worth) for kind in KINDS},
            {
                CACHE: (2, 0), TREASURE: (3, 10), BOULDER: (None, 0), BRAMBLE: (1, 2),
                GATE: (None, 0), CHEST: (None, 20), VINES: (None, 0), KEY: (None, 0),
                WOLF: (1, 1), BEETLE: (3, 3), CROW: (1, 1), GOBLIN: (2, 2), TROLL: (10, 10),
                POOL: (None, 0), REEDS: (None, 0), LURKER: (3, 3),
            },
        )  # fmt: skip

    def test_how_each_enemy_gets_about(self) -> None:
        self.assertEqual(
            {kind: (kind.walk, kind.every) for kind in ENEMIES},
            {WOLF: (Wander, 45), BEETLE: (Plod, 30), CROW: (Forage, 24), GOBLIN: (Chase, 36),
             TROLL: (Patrol, 42), LURKER: (Lurk, 18)},
        )  # fmt: skip
        self.assertFalse([kind for kind in KINDS if kind.walks and kind not in ENEMIES])

    def test_a_cache_leaves_a_ration_one_time_in_three_and_treasure_always(self) -> None:
        assert CACHE.leaves and TREASURE.leaves and CHEST.leaves
        self.assertAlmostEqual(CACHE.leaves.chance, 1 / 3)
        self.assertEqual((TREASURE.leaves.pickup, TREASURE.leaves.chance), (RATION, 1))
        self.assertEqual((CHEST.leaves.pickup, CHEST.leaves.chance), (FEAST, 1))

    def test_what_each_pickup_gives(self) -> None:
        for pickup, points, more, seconds in (
            (RATION, 1, 1, 0), (BERRIES, 0, 1, 0), (FEAST, 5, 3, 0),
            (TONIC, 1, 0, 8), (SHIELD, 1, 0, 12), (TRINKET, 1, 0, 10),
        ):  # fmt: skip
            with self.subTest(pickup.name):
                game = play(f"    S{pickup.mark}")
                steps(game, 4)
                self.assertEqual((game.score, game.line.length), (points, 6 + more))
                self.assertEqual(game.had.on(pickup), seconds > 0)
                self.assertEqual(pickup.seconds, seconds)

    def test_a_tonic_makes_bumps_free_and_the_party_hit_twice_as_hard(self) -> None:
        game = play("    SpT")
        steps(game, 8)
        tap(game, Control.RIGHT)
        steps(game, 1)
        self.assertEqual((game.score, game.line.length), (11, 6), "a fresh party broke treasure")

    def test_a_shield_blocks_three_bumps(self) -> None:
        game = play("    So#")
        steps(game, 8)
        for _ in range(2):
            tap(game, Control.RIGHT)
            steps(game, 1)
        self.assertEqual(game.line.length, 6)
        tap(game, Control.RIGHT)
        steps(game, 1)
        self.assertEqual(game.line.length, 5, "the fourth costs one")

    def test_a_trinket_keeps_a_goblin_off_and_not_a_beetle(self) -> None:
        for enemy, kept in ((GOBLIN, True), (BEETLE, False)):
            for trinket in (False, True):
                with self.subTest(enemy.name, trinket=trinket):
                    game = play("    S", speed=1000)
                    if trinket:
                        have(game.had, TRINKET)
                    tail = game.line.tail
                    game.ground.put(Thing(enemy, (tail[0] - 1, tail[1])))
                    steps(game, enemy.every)
                    self.assertEqual(game.line.length < 6, not (trinket and kept))

    def test_vines_slow_four_moves_and_reeds_two(self) -> None:
        self.assertEqual((VINES.slows, VINES.solid), (4, False))
        self.assertEqual((REEDS.slows, REEDS.solid), (2, False))


class LandTests(unittest.TestCase):
    def test_the_camp_is_calm(self) -> None:
        camp = LAND.area(1, START)
        self.assertEqual(camp.start, (7, 8))
        self.assertFalse([thing for thing in camp.things.values() if thing.kind.walks])
        self.assertEqual(set(camp.pickups.values()), {RATION})

    def test_each_comes_in_at_its_ring(self) -> None:
        firsts: dict[Kind | Pickup, int] = {
            WOLF: 1, CROW: 2, BEETLE: 2, GOBLIN: 3, TROLL: 4, TREASURE: 2, VINES: 2,
            TONIC: 2, SHIELD: 2, FEAST: 3, TRINKET: 3,
        }  # fmt: skip
        rings = {ring: set(found(ring)) for ring in range(1, 5)}
        for what, first in firsts.items():
            for ring, there in rings.items():
                self.assertEqual(what in there, ring >= first, (what.name, ring))
        for always in (CACHE, BRAMBLE, RATION, BERRIES, BOULDER):
            self.assertIn(always, rings[1])
        self.assertFalse(rings[4] & {KEY, GATE, CHEST}, "only in landmarks")

    def test_further_out_is_harder(self) -> None:
        near, far = found(1), found(8)

        def many(everything: list[Kind | Pickup], *what: Kind | Pickup) -> int:
            return sum(one in what for one in everything)

        self.assertGreater(many(far, *ENEMIES), 2 * many(near, *ENEMIES))
        self.assertGreater(many(far, BOULDER), 2 * many(near, BOULDER))
        self.assertLess(2 * many(far, RATION), many(near, RATION))
        self.assertGreater(many(far, BERRIES), many(near, BERRIES), "in their place")
        for rare in PICKUPS[2:]:
            self.assertLess(many(far, rare), many(far, RATION), rare.name)

    def test_the_landmarks(self) -> None:
        self.assertEqual(
            [(landmark.name, landmark.first) for landmark in LANDMARKS],
            [("The standing boulders", 2), ("The abandoned camp", 3), ("The goblin warren", 4),
             ("The troll's lair", 5)],
        )  # fmt: skip
        for landmark in LANDMARKS:
            there = [thing.kind for thing in read(landmark.rows, SIZE, LAND.legend).things]
            self.assertEqual(there.count(CHEST), 1, landmark.name)
        self.assertEqual(LAND.chance, 0.12)

    def test_everything_has_its_letter(self) -> None:
        self.assertEqual(len(LAND.legend.kinds), len(KINDS))
        self.assertEqual(len(LAND.legend.foods), len(PICKUPS))


class MarshTests(unittest.TestCase):
    def test_its_half_the_country_from_ring_4(self) -> None:
        self.assertEqual((MARSH.name, MARSH.first, MARSH.chance), ("Marsh", 4, 0.5))
        self.assertEqual(LAND.countries, (MARSH,))
        self.assertEqual((MARSH.landmarks, SHRINE.first), ((SHRINE,), 5))
        there = [thing.kind for thing in read(SHRINE.rows, SIZE, LAND.legend).things]
        self.assertEqual((there.count(CHEST), there.count(GATE), there.count(KEY)), (1, 1, 2))

    def test_what_grows_and_lives_there(self) -> None:
        marsh, wild = set(found(6, MARSH.recipe)), set(found(6))
        self.assertLessEqual({POOL, REEDS, LURKER, CACHE, TREASURE, CROW, BEETLE, *PICKUPS}, marsh)
        self.assertFalse(marsh & {BOULDER, VINES, WOLF, GOBLIN, TROLL})
        self.assertFalse(wild & {POOL, REEDS, LURKER})

    def test_there_are_reeds_a_lurker_and_food_in_every_marsh(self) -> None:
        for seed in range(50):
            area = MIRE.area(seed, (1, 0))
            kinds = [thing.kind for thing in area.things.values()]
            if CHEST in kinds:
                continue
            self.assertIn(kinds.count(LURKER), (1, 2))
            self.assertTrue(6 <= kinds.count(REEDS) <= 12)
            self.assertGreaterEqual(kinds.count(POOL), 5)
            self.assertLessEqual({RATION, BERRIES}, set(area.pickups.values()))

    def test_a_lurker_comes_out_bites_and_lies_low_again(self) -> None:
        game = play("    S", speed=1000)
        tail = game.line.tail
        lurker = Thing(LURKER, (tail[0], tail[1] + 4))
        game.ground.put(lurker)
        steps(game, 3 * LURKER.every)
        self.assertFalse(lurker.hidden)
        self.assertEqual(game.line.length, 6)
        steps(game, LURKER.every)
        self.assertEqual(game.line.length, 5)
        steps(game, LURKER.every)
        self.assertTrue(lurker.hidden and lurker.resting)


class ExpeditionTests(unittest.TestCase):
    def test_it_waits_at_the_camp(self) -> None:
        game = Expedition(1)
        steps(game, 100)
        self.assertIs(game.phase, Phase.READY)
        self.assertEqual((game.line.head, game.line.length), ((7, 8), 6))
        self.assertEqual((game.ring, game.score, game.pace), (0, 0, 22))
        self.assertEqual((game.width, game.height), (24, 18), "a line of words above and below")

    def test_each_new_ring_scores_quickens_and_earns_a_box(self) -> None:
        game = play("    S")
        steps(game, 4 * (SIZE - 4))
        self.assertEqual((game.ring, game.furthest, game.score), (1, 1, 10))
        self.assertEqual(Expedition.pace.fget(game), 21)  # type: ignore[attr-defined]
        self.assertEqual(boxes_earned(game), 1)
        game.furthest = 50
        self.assertEqual(Expedition.pace.fget(game), 14)  # type: ignore[attr-defined]

    def test_a_chest_scores_leaves_a_feast_and_earns_a_box(self) -> None:
        game = play("    SkC")
        steps(game, 8)
        self.assertEqual((game.chests, game.keys, game.score), (1, 0, 20))
        self.assertIs(game.ground.pickup_at((6, 8)), FEAST)
        self.assertEqual(boxes_earned(game), 1)

    def test_a_gate_is_no_chest(self) -> None:
        game = play("    SkD")
        steps(game, 8)
        self.assertEqual((game.keys, game.chests, boxes_earned(game)), (0, 0, 0))

    def test_no_one_left_ends_it(self) -> None:
        game = play("    S#")
        steps(game, 2000)
        assert game.fell is not None
        self.assertEqual(game.fell.into, SPENT)

    def test_an_enemy_far_off_stays_put(self) -> None:
        far, near = (("", "", "", "", "      b", *EMPTY[5:]) for _ in range(2))
        game = Steady(1, maker=maps({(3, 0): far, (1, 1): near}))
        wolves = [game.ground.thing_at(cell) for cell in ((3 * SIZE + 6, 4), (22, 20))]
        tap(game, Control.RIGHT)
        steps(game, WOLF.every)
        cells = [wolf.cell for wolf in wolves if wolf]
        self.assertEqual(cells[0], (3 * SIZE + 6, 4))
        self.assertNotEqual(cells[1], (22, 20))

    def test_it_replays_exactly(self) -> None:
        live = Expedition(7, for_level(4))
        for tick in range(4000):
            if tick % 89 == 0:
                tap(live, (Control.RIGHT, Control.DOWN, Control.LEFT, Control.UP)[tick % 4])
            live.step()
        again = replay(lambda seed: Expedition(seed, for_level(4)), 7, live.inputs, live.ticks)
        self.assertEqual(again.line.cells, live.line.cells)
        self.assertEqual((again.score, again.furthest), (live.score, live.furthest))


if __name__ == "__main__":
    unittest.main()

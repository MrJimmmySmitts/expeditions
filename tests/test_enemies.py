"""How each enemy walks, on its own: what it chooses from where it is and what it knows."""

from __future__ import annotations

import random
import unittest
from dataclasses import replace

from arcadekit.behaviours import Behaviour

from expeditions.wild.enemies import Chase, Forage, Patrol, Plod, Sight, Walk, Wander
from expeditions.wild.things import Kind

HERE = (5, 5)
RIGHT, DOWN, LEFT, UP = (6, 5), (5, 6), (4, 5), (5, 4)


def sight(*blocked: tuple[int, int]) -> Sight:
    """What's known in the open but for ``blocked``, with the party far off."""
    away = (50, 50)
    return Sight(frozenset({away}), away, (), 4, blocked.__contains__, random.Random(1))


class WalkTests(unittest.TestCase):
    def test_every_enemy_has_a_walk_and_no_obstacle_does(self) -> None:
        walks = {kind: kind.walk for kind in Kind if kind.enemy}
        self.assertEqual(
            walks,
            {Kind.WOLF: Wander, Kind.BEETLE: Plod, Kind.CROW: Forage, Kind.GOBLIN: Chase,
             Kind.TROLL: Patrol},
        )  # fmt: skip
        self.assertTrue(all(kind.steps > 0 for kind in walks))
        self.assertTrue(all(kind.steps == 0 for kind in Kind if kind not in walks))
        self.assertTrue(issubclass(Walk, Behaviour))

    def test_a_wanderer_doubles_back_only_when_it_must(self) -> None:
        walk = Wander()
        self.assertEqual({Wander().aim(HERE, sight(RIGHT, UP)) for _ in range(20)}, {DOWN})
        self.assertEqual(walk.aim(HERE, sight(RIGHT, DOWN, UP)), LEFT)
        self.assertEqual(walk.way, (-1, 0), "it faces the way it went")
        self.assertIsNone(walk.aim(HERE, sight(RIGHT, DOWN, LEFT, UP)))

    def test_a_plodder_turns_back_and_a_patrol_right(self) -> None:
        self.assertEqual(Plod().aim(HERE, sight()), RIGHT)
        self.assertEqual(Plod().aim(HERE, sight(RIGHT)), LEFT)
        self.assertIsNone(Plod().aim(HERE, sight(RIGHT, LEFT)))
        shut: list[tuple[int, int]] = []
        for turn in (RIGHT, DOWN, UP, LEFT):  # on, right, left, back
            self.assertEqual(Patrol().aim(HERE, sight(*shut)), turn)
            shut.append(turn)

    def test_a_forager_makes_for_the_nearest_food(self) -> None:
        known = replace(sight(), food=((5, 9), (3, 5)))
        self.assertEqual(Forage().aim(HERE, known), LEFT)

    def test_a_chaser_goes_after_a_party_near_enough(self) -> None:
        near = replace(sight(), tail=(5, 1), body=frozenset({(5, 1)}))
        self.assertEqual(Chase().aim(HERE, near), UP)
        far = replace(near, notice=3)
        gone = {Chase().aim(HERE, far) for _ in range(30)}
        self.assertEqual(gone, {RIGHT, DOWN, UP}, "too far to notice: it wanders")
        self.assertEqual(Chase().aim((5, 2), near), (5, 1), "onto it: that's a bite")

    def test_one_that_bit_or_was_calmed_keeps_off_the_party(self) -> None:
        near = replace(sight(), tail=UP, body=frozenset({UP}))
        bitten = Chase()
        bitten.bit(3)
        self.assertEqual(bitten.way, (-1, 0), "it turns away")
        self.assertNotEqual(bitten.aim(HERE, near), UP)
        self.assertNotEqual(Chase().aim(HERE, replace(near, calm=True)), UP)
        up = Plod(way=(0, -1))
        self.assertEqual(up.aim(HERE, replace(near, calm=True)), UP, "a beetle isn't calmed")

    def test_it_moves_once_in_so_many_steps_and_rests_as_they_pass(self) -> None:
        walk = Wander(rest=2)
        self.assertEqual([walk.due(3) for _ in range(6)], [False, False, True] * 2)
        self.assertEqual(walk.rest, 0)


if __name__ == "__main__":
    unittest.main()

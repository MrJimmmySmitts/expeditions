"""The two modes: Explore first, and Classic as it's always been."""

from __future__ import annotations

import unittest

from arcadekit.core import Control
from trekkit.snake import SnakeGame
from trekkit.worn import PLAIN, Worn
from worlds import steps, tap

from expeditions.modes import CLASSIC, EXPLORE, MODES, boxes_earned, make
from expeditions.party import Party, for_level
from expeditions.spec import SPEC
from expeditions.wild.expedition import Expedition

WORN = Worn(party="#d4a017")


class ModeTests(unittest.TestCase):
    def test_explore_first_then_the_classic(self) -> None:
        self.assertEqual(MODES, ((EXPLORE, "Explore"), (CLASSIC, "Classic")))
        self.assertEqual(SPEC.variants, MODES)
        self.assertIsInstance(make(1, "anything else"), Expedition)
        made = make(1, EXPLORE, Party(4, WORN))
        assert isinstance(made, Expedition)
        self.assertEqual((made.stats, made.worn), (for_level(4), WORN))
        self.assertEqual(made.party, for_level(4).party)
        self.assertIs(make(1, EXPLORE).worn, PLAIN)

    def test_the_classic(self) -> None:
        game = make(1, CLASSIC, Party(9, WORN))
        assert isinstance(game, SnakeGame)
        self.assertIs(game.worn, WORN)
        self.assertEqual((game.width, game.height), (24, 16))
        self.assertEqual(list(game.line.cells), [(12, 8), (11, 8), (10, 8)])
        self.assertEqual(game.pace, 15, "8 cells a second")
        game.score = 4
        self.assertEqual(game.pace, 14)
        game.score = 1000
        self.assertEqual(game.pace, 6)
        game.food = (0, 0)
        tap(game, Control.RIGHT)
        steps(game, 6 * 12)
        self.assertTrue(game.over, "the wall")
        self.assertEqual(boxes_earned(game), 0)


if __name__ == "__main__":
    unittest.main()

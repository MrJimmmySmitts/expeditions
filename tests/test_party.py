"""Who sets out: what each level gives the party, and what that comes to in the wilderness."""

from __future__ import annotations

import unittest

from trekkit.trek import Party as Able
from worlds import play, steps

from expeditions.party import FRESH, MOST, Stats, for_level


class StatsTests(unittest.TestCase):
    def test_level_one_is_a_fresh_party(self) -> None:
        self.assertEqual(for_level(1), FRESH)
        self.assertEqual(for_level(0), FRESH, "never below level 1")
        self.assertEqual(
            FRESH.party, Able(damage=1, spared=0, grace=36, more=0, notice=8), "0.3 s of grace"
        )

    def test_each_level_raises_the_next_stat_in_turn(self) -> None:
        self.assertEqual(for_level(2), Stats(might=1, level=2))
        self.assertEqual(for_level(6), Stats(1, 1, 1, 1, 1, level=6))
        self.assertEqual(for_level(7), Stats(2, 1, 1, 1, 1, level=7))

    def test_they_stop_at_their_most(self) -> None:
        self.assertEqual(for_level(13), Stats(3, 2, 3, 1, 3, level=13))
        self.assertEqual(for_level(99), Stats(3, 2, 3, 1, 3, level=99))
        self.assertEqual(sum(MOST.values()), 12)
        self.assertEqual(
            for_level(13).party, Able(damage=4, spared=0.5, grace=72, more=1, notice=2)
        )

    def test_the_summary_says_what_the_level_gives(self) -> None:
        self.assertEqual(FRESH.summary, "Level 1: a fresh party")
        self.assertEqual(for_level(3).summary, "Level 3: Might +1 · Armour +1")


class InTheWildernessTests(unittest.TestCase):
    def test_a_party_goes_out_with_what_its_level_gives(self) -> None:
        for stats, stalled in ((FRESH, True), (Stats(might=1), False)):
            game = play("    Sc", stats)
            steps(game, 4)
            self.assertEqual(game.stalled, stalled, "a cache takes 2")

    def test_only_might_opens_a_treasure_cache(self) -> None:
        plain, strong = play("    ST"), play("    ST", Stats(might=1))
        steps(plain, 180)
        self.assertTrue(plain.stalled)
        self.assertEqual(plain.score, 0)
        steps(strong, 4 + 36)
        self.assertEqual(strong.score, 10)

    def test_renown_recruits_more_from_a_ration(self) -> None:
        for stats, length in ((FRESH, 7), (Stats(renown=1), 8)):
            game = play("    Sa", stats)
            steps(game, 4)
            self.assertEqual(game.line.length, length)


if __name__ == "__main__":
    unittest.main()

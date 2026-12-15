"""Tests for the keeper: a finished game noted, the words, and what the screens are given."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from arcadeshell.records import record_text
from records_help import bests, book, top

from expeditions.classic import Snake
from expeditions.keeper import Keeper
from expeditions.ledger import note
from expeditions.modes import CLASSIC, EXPLORE
from expeditions.palette import DARK
from expeditions.progress import CHEST_XP, STEP, TOP, Progress, level_for, xp_earned, xp_for
from expeditions.save import NAME, Save, read
from expeditions.spec import SPEC
from expeditions.stats import MOST
from expeditions.wild.expedition import Expedition
from expeditions.words import finished_text, party_text, record_lines


def explored(score: int, furthest: int = 0, chests: int = 0) -> Expedition:
    """Return an expedition over: ``score``, as far as ring ``furthest``, ``chests`` opened."""
    game = Expedition(1)
    game.start()
    game.score, game.furthest, game.chests = score, furthest, chests
    game.end()
    return game


def classic(score: int) -> Snake:
    """Return a classic game over, with ``score``."""
    game = Snake(1)
    game.start()
    game.score = score
    game.end()
    return game


class ProgressTests(unittest.TestCase):
    def test_rings_and_chests_earn_experience_and_the_classic_none(self) -> None:
        self.assertEqual(xp_earned(explored(50, furthest=3, chests=2)), 3 + 2 * CHEST_XP)
        self.assertEqual(xp_earned(classic(40)), 0)

    def test_explore_come_from_experience_up_to_every_stat_at_its_most(self) -> None:
        self.assertEqual(TOP, 1 + sum(MOST.values()))
        self.assertEqual([xp_for(n) for n in (0, 1, 2, 3)], [0, 0, STEP, 3 * STEP])
        self.assertEqual(level_for(STEP - 1), 1)
        self.assertEqual(level_for(STEP), 2)
        self.assertEqual(level_for(10**9), TOP)
        self.assertEqual(Progress(xp_for(TOP)).into, (0, 0))


class LedgerTests(unittest.TestCase):
    def test_an_expedition_notes_its_score_its_ring_and_its_chests(self) -> None:
        save = Save()
        done = note(save, explored(120, furthest=4, chests=1))
        self.assertTrue(done.new_best, "a first expedition")
        self.assertEqual((done.xp, save.xp), (4 + CHEST_XP, 4 + CHEST_XP))
        self.assertEqual((bests(save), save.played), ({EXPLORE: 120}, {EXPLORE: 1}))
        self.assertEqual((save.furthest, save.chests), (4, 1))
        shorter = note(save, explored(30, furthest=2))
        self.assertFalse(shorter.new_best)
        self.assertEqual(shorter.best_before, 120)
        self.assertEqual((bests(save)[EXPLORE], save.furthest), (120, 4), "the best are kept")

    def test_a_classic_game_has_its_own_best_and_teaches_nothing(self) -> None:
        save = Save()
        done = note(save, classic(25))
        self.assertEqual((done.mode, done.xp, save.xp), (CLASSIC, 0, 0))
        self.assertEqual(bests(save), {CLASSIC: 25})


class WordsTests(unittest.TestCase):
    def test_what_a_finished_expedition_says(self) -> None:
        save = Save(xp=STEP - 3)
        first = finished_text(note(save, explored(80, furthest=3, chests=1)))
        self.assertEqual(
            first,
            "The party got as far as ring 3: 80 points, your best yet! 1 chest opened."
            f" +{3 + CHEST_XP} XP. The party reached level 2!",
        )
        later = finished_text(note(save, explored(10)))
        self.assertEqual(later, "The party got as far as ring 0: 10 points. Your best is 80.")
        self.assertIn("2 chests", finished_text(note(save, explored(5, chests=2))))
        self.assertEqual(finished_text(note(save, classic(7))), "7 rations, your best yet!")

    def test_the_party_and_the_records(self) -> None:
        self.assertEqual(party_text(Progress(STEP + 1)), f"Party 2 · 1/{2 * STEP} XP")
        self.assertIn("as strong", party_text(Progress(xp_for(TOP))))
        save = Save(
            records=book({EXPLORE: 1500}), played={EXPLORE: 4, CLASSIC: 1}, furthest=7, chests=3
        )
        self.assertEqual(
            record_lines(save),
            (
                "Explore: best 1,500, 4 expeditions",
                "Classic: best 0, 1 games",
                "Furthest ring reached: 7",
                "Chests opened: 3",
            ),
        )


class KeeperTests(unittest.TestCase):
    def setUp(self) -> None:
        self._dir = tempfile.TemporaryDirectory()
        self.addCleanup(self._dir.cleanup)
        self.path = Path(self._dir.name) / NAME
        self.told: list[str] = []
        self.changes = 0

        def changed() -> None:
            self.changes += 1

        self.keeper = Keeper(self.path, DARK, self.told.append, changed)

    def test_it_gives_the_screens_the_party_the_mode_and_the_best(self) -> None:
        self.assertEqual(self.keeper.player(SPEC).level, 1)
        self.assertEqual(self.keeper.variant(SPEC), EXPLORE)
        records = self.keeper.records(SPEC, EXPLORE)
        self.assertEqual(record_text(records, 0), "0")
        self.assertIs(self.keeper.colours, DARK)
        self.assertIsNone(self.keeper.prize_earned(SPEC), "no prizes on its own")

    def test_a_mode_picked_is_remembered_and_a_strange_one_is_not(self) -> None:
        self.keeper.remember_variant(SPEC, CLASSIC)
        self.assertEqual(read(self.path).mode, CLASSIC)
        self.keeper.remember_variant(SPEC, "tetris")
        self.assertEqual(read(self.path).mode, CLASSIC)

    def test_a_finished_game_is_written_at_once_and_said(self) -> None:
        self.keeper.save.xp = STEP - 1
        said = self.keeper.finished(SPEC, explored(60, furthest=1), EXPLORE)
        self.assertIn("your best yet!", said)
        self.assertIn("level 2", said)
        self.assertEqual(self.changes, 1)
        self.assertEqual(bests(read(self.path)), {EXPLORE: 60})
        self.assertEqual(self.keeper.player(SPEC).level, 2)
        self.assertEqual(top(self.keeper.records(SPEC, EXPLORE)), 60)
        self.keeper.say("hello")
        self.assertEqual(self.told, ["hello"])

    def test_a_game_of_another_kind_is_not_noted(self) -> None:
        self.assertEqual(self.keeper.finished(SPEC, object(), EXPLORE), "")  # type: ignore[arg-type]
        self.assertEqual(self.changes, 0)

    def test_a_damaged_save_is_said_and_set_aside(self) -> None:
        self.path.write_text("{oops", encoding="utf-8")
        Keeper(self.path, DARK, self.told.append)
        self.assertIn("damaged", self.told[-1])


if __name__ == "__main__":
    unittest.main()

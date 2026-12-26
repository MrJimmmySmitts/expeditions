"""What's kept between games: the level, the rings and records; a hostile save refused."""

from __future__ import annotations

import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from alloengine.keeper import Keeper
from trekkit.snake import SnakeGame

from expeditions.app import APP
from expeditions.modes import CLASSIC, EXPLORE, make
from expeditions.palette import DARK
from expeditions.party import Party
from expeditions.spec import SPEC
from expeditions.wild.expedition import Expedition
from expeditions.wild.things import CHEST


def entry(score: int) -> dict[str, object]:
    return {"score": score, "seconds": 61.5, "won": False, "at": "2026-12-20T10:00:00+00:00"}


OLD = {
    "version": 1,
    "xp": 13,
    "mode": "classic",
    "records": {"explore": {"ranking": "highest", "entries": [entry(412), entry(77)]}},
    "played": {"explore": 9, "classic": 1},
    "furthest": 6,
    "chests": 2,
}
"""A save as version 0.4.0 wrote it."""

OLDER = {
    "version": 1,
    "xp": 2,
    "mode": "explore",
    "best": {"explore": 340},
    "played": {"explore": 2},
}
"""One from before the top 10s."""


def explored(score: int, furthest: int = 0, chests: int = 0) -> Expedition:
    """Return an expedition over: ``score``, as far as ring ``furthest``, ``chests`` opened."""
    game = Expedition(1)
    game.start()
    game.score, game.furthest, game.beaten[CHEST] = score, furthest, chests
    game.end()
    return game


def classic(score: int) -> SnakeGame:
    """Return a classic game over, with ``score``."""
    game = make(1, CLASSIC)
    assert isinstance(game, SnakeGame)
    game.start()
    game.score = score
    game.end()
    return game


class KeeperTests(unittest.TestCase):
    def setUp(self) -> None:
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "save.json"
        self.said: list[str] = []

    def keeper(self) -> Keeper:
        return APP.make_host(self.path, DARK, self.said.append, lambda: None)

    def write(self, save: object) -> None:
        self.path.write_text(json.dumps(save), "utf-8")

    def test_a_new_party(self) -> None:
        keeper = self.keeper()
        self.assertEqual(keeper.level_text(), "Party 1 · 0/2 XP")
        self.assertEqual((keeper.variant(SPEC), keeper.player(SPEC)), (EXPLORE, Party(1)))
        self.assertEqual(self.said, [])

    def test_an_expedition_is_noted_and_its_rings_and_chests_teach(self) -> None:
        said = self.keeper().finished(SPEC, explored(8000, furthest=3, chests=1), EXPLORE)
        self.assertEqual(
            said,
            "The party got as far as ring 3: 8,000 points, your best yet! 1 chest opened."
            " +5 XP. The party reached level 2!",
        )
        keeper = self.keeper()
        self.assertEqual(keeper.level_text(), "Party 2 · 3/4 XP", "written at once")
        self.assertEqual(keeper.player(SPEC), Party(2))
        said = keeper.finished(SPEC, explored(10), EXPLORE)
        self.assertEqual(said, "The party got as far as ring 0: 10 points. Your best is 8,000.")
        self.assertIn("2 chests opened.", keeper.finished(SPEC, explored(5, 2, 2), EXPLORE))
        self.assertEqual(list(keeper.lines()), [
            "Explore: best 8,000, 3 expeditions", "Classic: best 0, 0 games",
            "Furthest ring reached: 3", "Chests opened: 3",
        ])  # fmt: skip

    def test_the_same_again_is_no_new_best(self) -> None:
        self.keeper().finished(SPEC, classic(50), CLASSIC)
        said = self.keeper().finished(SPEC, classic(50), CLASSIC)
        self.assertEqual(said, "50 rations. Your best is 50.")

    def test_the_classic_teaches_nothing(self) -> None:
        said = self.keeper().finished(SPEC, classic(70), CLASSIC)
        self.assertEqual(said, "70 rations, your best yet!")
        self.assertEqual(self.keeper().level_text(), "Party 1 · 0/2 XP")
        self.assertIn("Classic: best 70, 1 games", self.keeper().lines())

    def test_levels_come_from_experience_up_to_every_stat_at_its_most(self) -> None:
        for xp, says in ((1, "Party 1 · 1/2 XP"), (2, "Party 2 · 0/4 XP"),
                         (155, "Party 12 · 23/24 XP"),
                         (156, "Party 13 · as strong as a party gets"),
                         (10**9, "Party 13 · as strong as a party gets")):  # fmt: skip
            self.write({"version": 1, "xp": xp})
            self.assertEqual(self.keeper().level_text(), says)

    def test_the_mode_picked_is_remembered_and_a_strange_one_isnt(self) -> None:
        self.keeper().remember_variant(SPEC, CLASSIC)
        self.keeper().remember_variant(SPEC, "tetris")
        self.assertEqual(self.keeper().variant(SPEC), CLASSIC)

    def test_a_save_from_before_still_opens_and_is_kept_as_it_was(self) -> None:
        self.write(OLD)
        keeper = self.keeper()
        self.assertEqual(self.said, [])
        self.assertEqual(keeper.level_text(), "Party 4 · 1/8 XP")
        self.assertEqual(keeper.variant(SPEC), CLASSIC)
        self.assertEqual([e.score for e in keeper.records(SPEC, EXPLORE).entries], [412, 77])
        self.assertIn("Furthest ring reached: 6", keeper.lines())
        self.assertEqual(keeper.save.to_dict(), OLD)

    def test_a_best_from_before_the_records_is_the_first_of_them(self) -> None:
        self.write(OLDER)
        self.assertIn("Explore: best 340, 2 expeditions", self.keeper().lines())
        self.assertEqual(self.said, [])

    def test_a_hostile_save_is_put_aside_and_the_party_starts_afresh(self) -> None:
        hostile: tuple[object, ...] = (
            [], "save", {"version": 2}, {"version": 1, "xp": -1}, {"version": 1, "xp": 10**13},
            {"version": 1, "xp": True}, {"version": 1, "mode": "'; DROP TABLE saves; --"},
            {"version": 1, "played": {"tetris": 3}}, {"version": 1, "furthest": "far"},
            {"version": 1, "chests": -4}, {"version": 1, "best": {"tetris": 1}},
            {"version": 1, "records": {"tetris": []}}, {"version": 1, "records": "fast"},
            {"version": 1, "pad": "x" * 2_000_000},
        )  # fmt: skip
        for bad in hostile:
            with self.subTest(bad=str(bad)[:50]):
                self.said.clear()
                self.write(bad)
                self.assertEqual(self.keeper().level_text(), "Party 1 · 0/2 XP")
                self.assertTrue(self.said, "it says so")
                self.assertIn("damaged", self.said[0])
                self.assertTrue(self.said[0].endswith("so the party starts afresh."))
                self.assertTrue(self.path.with_name("save.json.damaged").exists())

    def test_where_it_is_kept(self) -> None:
        with mock.patch.dict(os.environ, {"EXPEDITIONS_HOME": "elsewhere"}):
            self.assertEqual(APP.save_path(), Path("elsewhere") / "save.json")
        with mock.patch.dict(os.environ, {"EXPEDITIONS_HOME": ""}):
            self.assertIn(APP.save_path().parent.name, ("Expeditions", "expeditions"))


if __name__ == "__main__":
    unittest.main()

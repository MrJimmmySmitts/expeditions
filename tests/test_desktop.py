"""Tests for the desktop window (Qt, offscreen): playing, the party, Records and the theme."""

from __future__ import annotations

import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")  # no windows pop up

try:
    from PySide6.QtCore import Qt
    from PySide6.QtTest import QTest
    from PySide6.QtWidgets import QApplication, QMessageBox
except ImportError:  # the desktop is optional
    QApplication = None  # type: ignore[assignment,misc]

from records_help import bests, book

from expeditions.classic import Snake
from expeditions.modes import CLASSIC, EXPLORE
from expeditions.palette import DARK, LIGHT
from expeditions.progress import xp_for
from expeditions.save import NAME, Save, read, store
from expeditions.wild.expedition import Expedition


@unittest.skipIf(QApplication is None, "PySide6 isn't installed")
class WindowTests(unittest.TestCase):
    def setUp(self) -> None:
        from expeditions.desktop.window import ExpeditionsWindow

        self.app = QApplication.instance() or QApplication([])
        self._dir = tempfile.TemporaryDirectory()
        self.addCleanup(self._dir.cleanup)
        self.path = Path(self._dir.name) / NAME
        store(self.path, Save(xp=xp_for(2) + 1, records=book({EXPLORE: 1_250})))
        self.window = ExpeditionsWindow(self.path, seed=1)
        self.addCleanup(self.window.close)
        self.window.show()
        self.app.processEvents()
        self.page = self.window.page

    def test_it_opens_in_explore_with_the_party_and_the_best(self) -> None:
        game = self.page.view.game
        assert isinstance(game, Expedition)
        self.assertEqual(game.stats.level, 2, "the party's level")
        self.assertIn("Expeditions", self.page.title.text())
        self.assertEqual(self.window.party.text(), "Party 2 · 1/4 XP")
        self.assertEqual(self.page.bar.best.text(), "1,250")
        self.assertIs(self.window.keeper.colours, DARK)

    def test_a_finished_expedition_is_kept_and_said(self) -> None:
        game = self.page.view.game
        assert isinstance(game, Expedition)
        game.start()
        game.score, game.furthest = 1_300, 2
        game.end()
        self.page.view.tick(0.1)
        self.assertIn("your best yet!", self.window.statusBar().currentMessage())
        self.assertEqual(bests(read(self.path))[EXPLORE], 1_300)
        self.assertEqual(self.window.party.text(), "Party 2 · 3/4 XP")

    def test_a_mode_is_remembered(self) -> None:
        self.page.pick(CLASSIC)
        self.assertEqual(read(self.path).mode, CLASSIC)
        self.assertIsInstance(self.page.view.game, Snake)
        self.assertEqual(self.page.bar.best.text(), "0")

    def test_records_and_the_theme(self) -> None:
        with mock.patch.object(QMessageBox, "exec", return_value=0):
            box = self.window.show_records()
        self.assertIn("Explore: best 1,250", box.text())
        self.assertEqual(self.window.theme.text(), "Light")
        self.window.theme.click()
        self.assertIs(self.window.keeper.colours, LIGHT)
        self.assertEqual(self.window.theme.text(), "Dark")
        self.assertFalse(self.page.view.grab().isNull(), "it draws in the light theme")

    def test_esc_closes_it(self) -> None:
        QTest.keyPress(self.page, Qt.Key.Key_Escape)
        self.assertFalse(self.window.isVisible())


@unittest.skipIf(QApplication is None, "PySide6 isn't installed")
class MainTests(unittest.TestCase):
    def test_it_starts_with_its_options_and_keeps_the_save_where_told(self) -> None:
        from expeditions.desktop import main as starting

        QApplication.instance() or QApplication([])
        with tempfile.TemporaryDirectory() as folder:
            environ = {"EXPEDITIONS_HOME": folder}
            with (
                mock.patch.dict(os.environ, environ),
                mock.patch.object(QApplication, "exec", return_value=0),
            ):
                self.assertEqual(starting.main(["--light", "--seed", "3"]), 0)
        chosen = starting.options(["--seed", "5"])
        self.assertEqual((chosen.light, chosen.seed), (False, 5))


if __name__ == "__main__":
    unittest.main()

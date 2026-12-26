"""Tests for what another app takes (Number Go Up): the game, never the standalone app."""

from __future__ import annotations

import subprocess
import sys
import unittest

STANDALONE = ("expeditions.app", "expeditions.progress", "alloengine.keeper",
              "expeditions.desktop", "expeditions.phone", "expeditions.__main__", "PySide6",
              "flet")  # fmt: skip


class EmbedTests(unittest.TestCase):
    def test_the_embedded_game_brings_in_none_of_the_standalone_app(self) -> None:
        listing = "print(' '.join(sorted(sys.modules)))"
        script = f"import sys; import expeditions.embed; {listing}"
        run = subprocess.run(
            [sys.executable, "-c", script], capture_output=True, text=True, check=True
        )
        loaded = set(run.stdout.split())
        pulled = sorted(name for name in loaded if name.startswith(STANDALONE))
        self.assertEqual(pulled, [])
        self.assertIn("expeditions.wild.expedition", loaded)

    def test_it_names_what_it_holds(self) -> None:
        from expeditions import embed

        for name in embed.__all__:
            self.assertTrue(hasattr(embed, name), name)
        self.assertEqual(embed.SPEC.name, "Expeditions")

    def test_it_makes_either_mode(self) -> None:
        from expeditions import embed

        self.assertIsInstance(embed.make(1, embed.EXPLORE, embed.Party()), embed.Expedition)
        self.assertIsInstance(embed.make(1, embed.CLASSIC, embed.Party()), embed.SnakeGame)
        dressed = embed.make(1, embed.EXPLORE, embed.Party(3, embed.Worn(party="#d4a017")))
        self.assertEqual(dressed.worn.party, "#d4a017")
        self.assertEqual(embed.for_level(3).level, 3)

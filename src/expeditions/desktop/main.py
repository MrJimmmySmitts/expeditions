"""Starting the game on the desktop: ``python -m expeditions`` (or ``Expeditions.pyw``).

Options: ``--light`` for the light theme, ``--seed N`` for a set first game.
The save is kept in :func:`~expeditions.save.save_dir` (``EXPEDITIONS_HOME``
to try it with a throwaway one).
"""

from __future__ import annotations

import argparse
import sys

from PySide6.QtWidgets import QApplication

from expeditions.desktop.window import TITLE, ExpeditionsWindow
from expeditions.save import NAME, save_dir


def options(arguments: list[str]) -> argparse.Namespace:
    """Return the options in ``arguments``."""
    parser = argparse.ArgumentParser(prog="expeditions", description=TITLE)
    parser.add_argument("--light", action="store_true", help="use the light theme")
    parser.add_argument("--seed", type=int, default=None, help="the first game's seed")
    return parser.parse_args(arguments)


def main(arguments: list[str] | None = None) -> int:
    """Open the game's window and run until it's closed; return the exit status."""
    chosen = options(sys.argv[1:] if arguments is None else arguments)
    app = QApplication.instance() or QApplication(sys.argv[:1])
    app.setApplicationName(TITLE)
    window = ExpeditionsWindow(save_dir() / NAME, light=chosen.light, seed=chosen.seed)
    window.show()
    return app.exec()

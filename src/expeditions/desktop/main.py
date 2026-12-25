"""Expeditions' window: ``python -m expeditions``, or ``Expeditions.pyw``.

Options: ``--light`` for the light theme, ``--seed N`` for a set first game. The save is kept
in :func:`~expeditions.save.save_dir` (``EXPEDITIONS_HOME`` to try it with a throwaway one).
"""

from __future__ import annotations

from arcadeshell.qt.app import main as run

from expeditions.app import APP


def main(arguments: list[str] | None = None) -> int:
    """Open the window and run until it's closed; return the exit status."""
    return run(APP, arguments)

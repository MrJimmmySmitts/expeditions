"""Names vulture thinks unused, each checked by hand: what calls them, it can't see.

arcadekit calls a game's ``update``, ``pressed`` and ``pointed``; arcadeshell reads its
``score``, and its screens call the keeper's host methods; an app with prizes (Number Go Up)
gives a box for each of ``boxes_earned``. Rewrite with
``python -m vulture src --min-confidence 60 --make-whitelist``, only after checking.
"""

_.pressed  # unused method (src\expeditions\classic.py)
_.pointed  # unused method (src\expeditions\classic.py)
_.score  # unused attribute (src\expeditions\classic.py): arcadeshell keeps it
_.boxes_earned  # unused function (src\expeditions\modes.py): an app with prizes gives them
_.player  # unused method (src\expeditions\keeper.py)
_.remember_variant  # unused method (src\expeditions\keeper.py)
_.records  # unused method (src\expeditions\keeper.py)
_.finished  # unused method (src\expeditions\keeper.py)
_.prize_earned  # unused method (src\expeditions\keeper.py)
_.say  # unused method (src\expeditions\keeper.py)
_.update  # unused method (src\expeditions\classic.py, src\expeditions\wild\march.py)

"""Classic: the classic snake, as a party in single file on a walled field (no toolkit).

The party moves one cell at a time across a walled grid. Steer it with the
arrow keys onto the ration: it grows a cell and scores a point, and a new ration
appears on a free cell. It speeds up every few rations. Running into a wall or
into itself ends the game; so does filling the whole grid (a perfect game).

What makes it feel right:

* **Turns are queued.** Two quick presses between moves (say up, then left,
  to double back along the next row) are both kept and made on the next two
  moves, instead of the second overwriting the first. A turn straight back
  into the party's own neck, or one that doesn't change its way, is ignored.
* **The back moves first.** The leader may move into the cell the last adventurer
  is leaving, unless the party is growing (then the last one stays put).
* **It waits.** Nothing moves until the first arrow key, which also sets the
  way it sets off (any way but straight back).
"""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass
from enum import Enum

from arcadekit.core import ArcadeGame, Control, Phase

from expeditions.outfit import PLAIN

COLUMNS = 24
ROWS = 16
START_LENGTH = 3
START_STEPS = 15  # steps per move at first: 8 cells a second
FASTEST_STEPS = 6  # 20 cells a second
RATIONS_PER_SPEED_UP = 4
MOST_QUEUED = 2  # turns kept ahead of the party

Cell = tuple[int, int]


class Way(Enum):
    """A way to move: (columns across, rows down)."""

    UP = (0, -1)
    DOWN = (0, 1)
    LEFT = (-1, 0)
    RIGHT = (1, 0)

    def __init__(self, across: int, down: int) -> None:
        """Unpack the member's value into named attributes."""
        self.across = across
        self.down = down

    def opposite(self, other: Way) -> bool:
        """Return whether ``other`` is straight back the way this one came."""
        return (self.across, self.down) == (-other.across, -other.down)


WAYS = {
    Control.UP: Way.UP,
    Control.DOWN: Way.DOWN,
    Control.LEFT: Way.LEFT,
    Control.RIGHT: Way.RIGHT,
}


@dataclass(frozen=True)
class Crash:
    """Where and why the game ended: the cell the leader tried to move into."""

    cell: Cell
    into: str  # "wall" or "self"


class Snake(ArcadeGame):
    """One game of Snake. The score is the rations eaten."""

    width = float(COLUMNS)
    height = float(ROWS)

    def __init__(self, seed: int) -> None:
        """Start a game: a short party in the middle, heading right, and a ration."""
        super().__init__(seed)
        middle = (COLUMNS // 2, ROWS // 2)
        self.body: deque[Cell] = deque(
            (middle[0] - i, middle[1]) for i in range(START_LENGTH)
        )  # the leader first
        self.way = Way.RIGHT
        self.turns: deque[Way] = deque()
        self.ration: Cell | None = None
        self.crash: Crash | None = None
        self.outfit = PLAIN  # what it's drawn in (the rules don't read it)
        self._since_move = 0
        self._place_ration()

    # ----- what the UI reads -----

    @property
    def head(self) -> Cell:
        """Return the leader's cell."""
        return self.body[0]

    @property
    def steps_per_move(self) -> int:
        """Return how many steps pass between moves (fewer as more rations are eaten)."""
        faster = self.score // RATIONS_PER_SPEED_UP
        return max(START_STEPS - faster, FASTEST_STEPS)

    # ----- input -----

    def pressed(self, control: Control) -> None:
        """Queue a turn (and set off, on the first one)."""
        way = WAYS.get(control)
        if way is None:
            return
        if self.phase is Phase.READY:
            if not way.opposite(self.way):
                self.way = way
            self.start()
            return
        last = self.turns[-1] if self.turns else self.way
        if way is last or way.opposite(last) or len(self.turns) >= MOST_QUEUED:
            return
        self.turns.append(way)

    def pointed(self, x: float, y: float, *, alt: bool) -> None:
        """Set off the way it faces, on a click or tap (turns are the arrows')."""
        del x, y, alt
        self.start()

    # ----- the rules -----

    def update(self) -> None:
        """Move one cell once enough steps have passed."""
        self._since_move += 1
        if self._since_move >= self.steps_per_move:
            self._since_move = 0
            self.move()

    def move(self) -> None:
        """Move the party one cell: turning, eating, growing or crashing."""
        if self.turns:
            self.way = self.turns.popleft()
        x, y = self.head
        ahead = (x + self.way.across, y + self.way.down)
        eating = ahead == self.ration
        if not (0 <= ahead[0] < COLUMNS and 0 <= ahead[1] < ROWS):
            self._crash(ahead, "wall")
            return
        body = list(self.body) if eating else list(self.body)[:-1]  # the back moves first
        if ahead in body:
            self._crash(ahead, "self")
            return
        self.body.appendleft(ahead)
        if eating:
            self.score += 1
            self._place_ration()
        else:
            self.body.pop()

    def _crash(self, cell: Cell, into: str) -> None:
        self.crash = Crash(cell, into)
        self.end()

    def _place_ration(self) -> None:
        taken = set(self.body)
        free = [(x, y) for y in range(ROWS) for x in range(COLUMNS) if (x, y) not in taken]
        if not free:
            self.ration = None
            self.won = True
            self.end()
            return
        self.ration = self.random.choice(free)

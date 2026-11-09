"""Shared value types of the Cubic domain (definitions only)."""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum

# Fixed by the course requirements: Cubic is played on a 4x4x4 grid,
# and a win is a line of four markers.
BOARD_SIZE = 4
WIN_LENGTH = 4


class PlayerId(Enum):
    """Identifies one of the two sides."""

    FIRST = 1
    SECOND = 2


class GameStatus(Enum):
    """Outcome classification of a position."""

    IN_PROGRESS = "in_progress"
    WON = "won"
    DRAW = "draw"


@dataclass(frozen=True)
class Coordinate:
    """A cell on the 3D grid. Axis meaning/origin: see OPEN_QUESTIONS.md (Q3)."""

    x: int
    y: int
    z: int


@dataclass(frozen=True)
class Move:
    """Placing one marker of `player` on `coordinate`."""

    player: PlayerId
    coordinate: Coordinate


def opponent(player: PlayerId) -> PlayerId:
    """The other side."""
    return PlayerId.SECOND if player is PlayerId.FIRST else PlayerId.FIRST

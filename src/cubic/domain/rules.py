"""Rules contract: legality, win/draw detection."""
from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Iterable, Optional

from cubic.domain.board import Board
from cubic.domain.types import Coordinate, GameStatus, Move, PlayerId


class RulesEngine(ABC):
    """Single source of truth for what is legal and who has won."""

    @abstractmethod
    def legal_moves(self, board: Board, player: PlayerId) -> Iterable[Move]:
        """All legal moves for `player` in this position."""

    @abstractmethod
    def is_legal(self, board: Board, move: Move) -> bool:
        """Whether `move` may be played now."""

    @abstractmethod
    def status(self, board: Board) -> GameStatus:
        """IN_PROGRESS, WON or DRAW."""

    @abstractmethod
    def winner(self, board: Board) -> Optional[PlayerId]:
        """The winning side, or None."""

    @abstractmethod
    def winning_lines(self) -> Iterable[tuple[Coordinate, ...]]:
        """The catalogue of all lines of four on the 4x4x4 grid."""

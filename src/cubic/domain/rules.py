"""Legality, win/draw detection (M1). Single source of truth for the rules."""
from __future__ import annotations

from typing import Iterable, Optional

from cubic.domain.board import Board
from cubic.domain.types import Coordinate, GameStatus, Move, PlayerId


class RulesEngine:
    def __init__(self) -> None:
        """Build the 76 winning lines once."""
        raise NotImplementedError("RulesEngine.__init__: not implemented (team task)")

    def legal_moves(self, board: Board, player: PlayerId) -> list[Move]:
        """One Move per empty cell; empty list if the game is over."""
        raise NotImplementedError("RulesEngine.legal_moves: not implemented (team task)")

    def is_legal(self, board: Board, move: Move) -> bool:
        """Cell in range and empty, and game still in progress."""
        raise NotImplementedError("RulesEngine.is_legal: not implemented (team task)")

    def status(self, board: Board) -> GameStatus:
        """IN_PROGRESS, WON or DRAW."""
        raise NotImplementedError("RulesEngine.status: not implemented (team task)")

    def winner(self, board: Board) -> Optional[PlayerId]:
        """The winning side, or None."""
        raise NotImplementedError("RulesEngine.winner: not implemented (team task)")

    def winning_lines(self) -> Iterable[tuple[Coordinate, ...]]:
        """All 76 lines of four."""
        raise NotImplementedError("RulesEngine.winning_lines: not implemented (team task)")

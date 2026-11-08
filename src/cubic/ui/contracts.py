"""What the game layer needs from any UI, independent of toolkit."""
from __future__ import annotations

from abc import ABC, abstractmethod

from cubic.domain.board import Board
from cubic.domain.types import GameStatus, Move, PlayerId
from cubic.engine.search.models import SearchResult


class GameView(ABC):
    @abstractmethod
    def render_board(self, board: Board) -> None:
        """Display the 4x4x4 grid."""

    @abstractmethod
    def request_human_move(self, board: Board, player: PlayerId) -> Move:
        """Let the user pick a cell and return the resulting move."""

    @abstractmethod
    def show_ai_decision(self, move: Move, result: SearchResult) -> None:
        """Present the AI's move in an understandable manner."""

    @abstractmethod
    def show_status(self, status: GameStatus, winner: PlayerId | None) -> None:
        """Announce win / draw / in-progress."""

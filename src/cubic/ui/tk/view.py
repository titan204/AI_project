"""Tkinter implementation of the GameView contract. TO BE IMPLEMENTED by the UI team."""
from __future__ import annotations

from cubic.domain.board import Board
from cubic.domain.types import GameStatus, Move, PlayerId
from cubic.engine.search.models import SearchResult
from cubic.ui.contracts import GameView


class TkGameView(GameView):
    def render_board(self, board: Board) -> None:
        raise NotImplementedError("TkGameView.render_board: not implemented (team task)")

    def request_human_move(self, board: Board, player: PlayerId) -> Move:
        raise NotImplementedError("TkGameView.request_human_move: not implemented (team task)")

    def show_ai_decision(self, move: Move, result: SearchResult) -> None:
        raise NotImplementedError("TkGameView.show_ai_decision: not implemented (team task)")

    def show_status(self, status: GameStatus, winner: PlayerId | None) -> None:
        raise NotImplementedError("TkGameView.show_status: not implemented (team task)")

"""Main window (M6). Used directly by composition."""
from __future__ import annotations

from cubic.domain.board import Board
from cubic.domain.types import Coordinate, GameStatus, Move, PlayerId
from cubic.engine.search.models import SearchResult


class TkGameView:
    def __init__(self, root: object | None = None) -> None:
        raise NotImplementedError("TkGameView.__init__: not implemented (team task)")

    def render_board(self, board: Board) -> None:
        raise NotImplementedError("TkGameView.render_board: not implemented (team task)")

    def request_human_move(self, board: Board, player: PlayerId) -> Move:
        """Block (root.wait_variable) until a cell is clicked; GameWindowClosed if closed."""
        raise NotImplementedError("TkGameView.request_human_move: not implemented (team task)")

    def show_ai_decision(self, move: Move, result: SearchResult) -> None:
        raise NotImplementedError("TkGameView.show_ai_decision: not implemented (team task)")

    def show_status(self, status: GameStatus, winner: PlayerId | None) -> None:
        raise NotImplementedError("TkGameView.show_status: not implemented (team task)")

    def set_message(self, text: str) -> None:
        raise NotImplementedError("TkGameView.set_message: not implemented (team task)")

    def highlight_cells(self, coords: list[Coordinate]) -> None:
        raise NotImplementedError("TkGameView.highlight_cells: not implemented (team task)")

    def wait_for_new_game_or_close(self) -> bool:
        """True = New Game pressed, False = window closed."""
        raise NotImplementedError("TkGameView.wait_for_new_game_or_close: not implemented (team task)")

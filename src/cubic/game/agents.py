"""Participants (M4). Both have choose_move(board, player) -> Move."""
from __future__ import annotations

from typing import Callable

from cubic.domain.board import Board
from cubic.domain.types import Move, PlayerId
from cubic.engine.search.models import SearchConfig, SearchResult


class HumanAgent:
    """Delegates the move choice to a callback (the UI)."""

    def __init__(self, request_move: Callable[[Board, PlayerId], Move]) -> None:
        self._request_move = request_move

    def choose_move(self, board: Board, player: PlayerId) -> Move:
        """Ask the injected callback for the human's move."""
        return self._request_move(board, player)


class AIAgent:
    """Chooses moves by running an injected search algorithm."""

    def __init__(self, search: object, config: SearchConfig) -> None:
        """`search`: MinimaxSearch or AlphaBetaSearch."""
        self._search = search
        self._config = config
        self.last_result: SearchResult | None = None

    def choose_move(self, board: Board, player: PlayerId) -> Move:
        """Search for the best move, remember the result, and return the move."""
        result = self._search.find_best_move(board, player, self._config)  # type: ignore[attr-defined]
        self.last_result = result
        return result.best_move

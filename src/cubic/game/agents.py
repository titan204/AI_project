"""Participants (M4). Both have choose_move(board, player) -> Move."""
from __future__ import annotations

from typing import Callable

from cubic.domain.board import Board
from cubic.domain.types import Move, PlayerId
from cubic.engine.search.models import SearchConfig, SearchResult


class HumanAgent:
    def __init__(self, request_move: Callable[[Board, PlayerId], Move]) -> None:
        self._request_move = request_move

    def choose_move(self, board: Board, player: PlayerId) -> Move:
        raise NotImplementedError("HumanAgent.choose_move: not implemented (team task)")


class AIAgent:
    def __init__(self, search: object, config: SearchConfig) -> None:
        """`search`: MinimaxSearch or AlphaBetaSearch."""
        self._search = search
        self._config = config
        self.last_result: SearchResult | None = None

    def choose_move(self, board: Board, player: PlayerId) -> Move:
        raise NotImplementedError("AIAgent.choose_move: not implemented (team task)")

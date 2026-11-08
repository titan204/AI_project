"""Minimax with Alpha-Beta Pruning. TO BE IMPLEMENTED by the engine team."""
from __future__ import annotations

from cubic.domain.board import Board
from cubic.domain.types import PlayerId
from cubic.engine.search.base import SearchAlgorithm
from cubic.engine.search.models import SearchConfig, SearchResult


class AlphaBetaSearch(SearchAlgorithm):
    def find_best_move(
        self, board: Board, player: PlayerId, config: SearchConfig
    ) -> SearchResult:
        raise NotImplementedError("Alpha-Beta: not implemented (team task)")

"""Plain Minimax, no pruning (M3)."""
from __future__ import annotations

from cubic.domain.board import Board
from cubic.domain.rules import RulesEngine
from cubic.domain.types import PlayerId
from cubic.engine.search.models import SearchConfig, SearchResult


class MinimaxSearch:
    def __init__(self, rules: RulesEngine, heuristic: object) -> None:
        """`heuristic`: any object with evaluate(board, perspective)."""
        raise NotImplementedError("MinimaxSearch.__init__: not implemented (team task)")

    def find_best_move(
        self, board: Board, player: PlayerId, config: SearchConfig
    ) -> SearchResult:
        raise NotImplementedError("MinimaxSearch.find_best_move: not implemented (team task)")
